"""
Write tests here proving:
  1. Happy path: running the check against fixtures/plan.json flags the resources that are
     missing `landlord_account_id` and passes the rest. Work out the right result for every
     entry in the fixture from the rules in scripts/cost_tag_check.py.
  2. Idempotency: running the check twice against the same plan file produces the same
     result both times, with no duplicated output.

Use a test double / your own in-memory plan dict where you don't need a real file on disk —
you don't need to shell out to the real script for every case.
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.cost_tag_check import check_plan, find_missing_tags

REPO_ROOT = Path(__file__).resolve().parent.parent
FIXTURE = REPO_ROOT / "fixtures" / "plan.json"

FIXTURE_FAILURES = [
    "aws_lambda_function.mls_feed_sync",  # tags: {}
    "aws_s3_bucket.listing_media",  # only tenant_id, the wrong key
    "aws_s3_bucket.scratch",  # tags: null
]
FIXTURE_NOT_FLAGGED = [
    "aws_s3_bucket.landlord_media[0]",  # create, has the tag
    "aws_lambda_function.screening_report_export",  # update, has the tag
    "aws_lambda_function.report_worker",  # replace, has the tag
    "aws_s3_bucket.audit_logs",  # tag only in tags_all (provider default_tags)
    "aws_s3_bucket_lifecycle_configuration.listing_media_archive",  # no tags key: not taggable
    "aws_lambda_function.legacy_exporter",  # pure delete
    "aws_lambda_function.notifier",  # no-op
]


# --- Test doubles: in-memory plans, no files, no AWS -------------------------------------------


def resource(address, actions, after, rtype="aws_s3_bucket"):
    return {
        "address": address,
        "type": rtype,
        "name": address.split(".")[-1],
        "change": {"actions": actions, "after": after},
    }


def plan(*resources):
    return {"format_version": "1.2", "resource_changes": list(resources)}


def load_fixture():
    return json.loads(FIXTURE.read_text())


def write_plan(tmp_path, data, name="plan.json"):
    path = tmp_path / name
    path.write_text(json.dumps(data, indent=2))
    return path


# --- 1. Happy path against the real fixture -----------------------------------------------------


def test_fixture_flags_exactly_the_resources_missing_the_tag():
    assert find_missing_tags(load_fixture()) == FIXTURE_FAILURES


def test_fixture_check_fails_and_prints_each_missing_address(capsys):
    exit_code = check_plan(str(FIXTURE))
    out = capsys.readouterr().out

    assert exit_code == 1
    for address in FIXTURE_FAILURES:
        assert f"  - {address}\n" in out
    for address in FIXTURE_NOT_FLAGGED:
        assert address not in out


def test_cli_exit_code_on_fixture():
    """One real run of the script as CI would call it; the other tests call it in-process."""
    result = subprocess.run(
        [sys.executable, "scripts/cost_tag_check.py", "fixtures/plan.json"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "aws_s3_bucket.listing_media" in result.stdout


# --- 2. Each rule on its own, with in-memory plans ---------------------------------------------

TAGGED = {"tags": {"landlord_account_id": "la-001"}}


@pytest.mark.parametrize(
    "actions, after, flagged",
    [
        # Which actions are checked
        (["create"], {"tags": {}}, True),
        (["update"], {"tags": {}}, True),
        (["delete", "create"], {"tags": {}}, True),  # replace
        (["create", "delete"], {"tags": {}}, True),  # create-before-destroy replace
        (["delete"], None, False),
        (["no-op"], {"tags": {}}, False),
        (["read"], {"tags": {}}, False),
        # What counts as taggable
        (["create"], {"bucket": "b"}, False),  # no tags key
        (["create"], {"tags": None}, True),
        # The tag itself
        (["create"], TAGGED, False),
        (["create"], {"tags": {"tenant_id": "ten-001"}}, True),  # wrong key
        (["create"], {"tags": {"landlord_account_id": ""}}, True),
        (["create"], {"tags": {"landlord_account_id": "   "}}, True),
        (["create"], {"tags": {"landlord_account_id": None}}, True),
        # Where effective tags come from
        (["create"], {"tags": {}, "tags_all": {"landlord_account_id": "la-001"}}, False),
        (["create"], {"tags": {"landlord_account_id": "la-001"}, "tags_all": {}}, True),
        (["create"], {"tags": {"landlord_account_id": "la-001"}, "tags_all": None}, True),
    ],
)
def test_rules(actions, after, flagged):
    missing = find_missing_tags(plan(resource("aws_s3_bucket.x", actions, after)))
    assert missing == (["aws_s3_bucket.x"] if flagged else [])


def test_any_resource_type_is_checked():
    """Nothing is hardcoded to the fixture's resource types or names."""
    doubles = plan(
        resource("aws_dynamodb_table.leases", ["create"], {"tags": {}}, rtype="aws_dynamodb_table"),
        resource("module.billing.aws_sqs_queue.invoices", ["update"], TAGGED, rtype="aws_sqs_queue"),
        resource("google_storage_bucket.photos", ["create"], {"tags": {"team": "x"}}, rtype="google_storage_bucket"),
    )
    assert find_missing_tags(doubles) == ["aws_dynamodb_table.leases", "google_storage_bucket.photos"]


def test_clean_plan_passes(tmp_path, capsys):
    path = write_plan(tmp_path, plan(resource("aws_s3_bucket.ok", ["create"], TAGGED)))

    assert check_plan(str(path)) == 0
    assert "OK" in capsys.readouterr().out


def test_empty_plan_passes():
    assert find_missing_tags({"format_version": "1.2", "resource_changes": []}) == []
    assert find_missing_tags({"format_version": "1.2"}) == []


# --- 3. Edited copies of the fixture (the "edit a copy and re-run" check) ---------------------


def test_edited_fixture_copy_passes_once_every_resource_is_tagged(tmp_path):
    data = load_fixture()
    for rc in data["resource_changes"]:
        if rc["address"] in FIXTURE_FAILURES:
            rc["change"]["after"]["tags"] = {"landlord_account_id": "la-001"}

    assert check_plan(str(write_plan(tmp_path, data))) == 0


def test_edited_fixture_copy_flags_a_newly_untagged_resource():
    data = load_fixture()
    for rc in data["resource_changes"]:
        if rc["address"] == "aws_s3_bucket.landlord_media[0]":
            rc["change"]["after"]["tags"] = {"tenant_id": "ten-001"}

    assert find_missing_tags(data) == sorted(FIXTURE_FAILURES + ["aws_s3_bucket.landlord_media[0]"])


def test_edited_fixture_copy_with_an_added_resource():
    data = load_fixture()
    data["resource_changes"].append(
        resource("aws_cloudfront_distribution.cdn", ["create"], {"tags": {}}, rtype="aws_cloudfront_distribution")
    )

    assert "aws_cloudfront_distribution.cdn" in find_missing_tags(data)


# --- 4. Idempotency -------------------------------------------------------------------------------


def test_running_twice_gives_identical_output_and_exit_code(tmp_path, capsys):
    path = write_plan(tmp_path, load_fixture())

    first_code = check_plan(str(path))
    first_out = capsys.readouterr().out
    second_code = check_plan(str(path))
    second_out = capsys.readouterr().out

    assert first_code == second_code == 1
    assert first_out == second_out
    for address in FIXTURE_FAILURES:
        assert first_out.count(address) == 1


def test_running_leaves_no_state_behind(tmp_path):
    path = write_plan(tmp_path, load_fixture())
    before = path.read_bytes()

    check_plan(str(path))
    check_plan(str(path))

    assert path.read_bytes() == before  # plan untouched
    assert sorted(p.name for p in tmp_path.iterdir()) == ["plan.json"]  # no marker or report files


def test_same_resource_listed_twice_is_reported_once():
    duplicated = plan(
        resource("aws_s3_bucket.dup", ["create"], {"tags": {}}),
        resource("aws_s3_bucket.dup", ["create"], {"tags": {}}),
    )
    assert find_missing_tags(duplicated) == ["aws_s3_bucket.dup"]


def test_resource_order_does_not_change_the_result():
    data = load_fixture()
    reordered = copy.deepcopy(data)
    reordered["resource_changes"].reverse()

    assert find_missing_tags(reordered) == find_missing_tags(data)


# --- 5. Input we can't read fails closed ----------------------------------------------------------


def test_invalid_json_fails(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{ not json")

    assert check_plan(str(path)) == 2


def test_missing_file_fails(tmp_path):
    assert check_plan(str(tmp_path / "does-not-exist.json")) == 2


def test_non_object_plan_fails(tmp_path):
    assert check_plan(str(write_plan(tmp_path, ["not", "a", "plan"]))) == 2
