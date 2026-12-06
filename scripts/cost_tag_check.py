"""
B2, part 2 — implement the cost-tagging check.

Read fixtures/plan.json for the shape of a `terraform show -json` plan: a `resource_changes`
list, where each entry has a `type`, an `address`, and `change.after`.

Implement check_plan() so it:
  - Looks at every resource whose `change.actions` includes "create" or "update". A replace
    shows up as ["delete", "create"], so it counts. Skip everything else: "no-op", "read" and
    a pure "delete".
  - Only checks resources that can carry tags. An entry is taggable when `change.after` has a
    `tags` key (its value may be null or {}). An entry with no `tags` key, such as a lifecycle
    configuration, is not taggable and must not be flagged.
  - Reads a resource's effective tags from `tags_all` when that key is present, and from `tags`
    otherwise (provider default_tags only show up in `tags_all`).
  - Fails (returns a non-zero exit code) if the effective tags are missing `landlord_account_id`
    or it is blank. That tag identifies the real billing unit, per README.md's domain model —
    not whatever tag the resource happens to already carry.
  - Is idempotent: running this twice against the same plan file produces the same result,
    with no duplicate output and no flipped pass/fail.
  - Prints which specific resource address(es) are missing the tag.

Run manually: python scripts/cost_tag_check.py fixtures/plan.json

Exit codes: 0 = pass, 1 = at least one resource is missing the tag, 2 = the plan could not be
read (missing file, invalid JSON, wrong shape). A plan we can't read never passes.
"""
import hashlib
import json
import sys

REQUIRED_TAG = "landlord_account_id"
CHECKED_ACTIONS = {"create", "update"}


def find_missing_tags(plan: dict) -> list[str]:
    """
    Pure function: no I/O, no state. Returns the addresses of taggable resources being created
    or updated whose effective tags lack a non-blank `landlord_account_id`.

    Works on any resource type: nothing here knows about the resources in the fixture.
    Addresses are de-duplicated and sorted, so the same plan always gives the same list.
    """
    missing = set()
    for index, resource in enumerate(plan.get("resource_changes") or []):
        if not isinstance(resource, dict):
            missing.add(f"<resource_changes[{index}]: not an object>")
            continue
        change = resource.get("change") or {}
        actions = change.get("actions") or []
        if not CHECKED_ACTIONS.intersection(actions):
            continue  # no-op, read, or a pure delete

        after = change.get("after")
        if not isinstance(after, dict) or "tags" not in after:
            continue  # this resource can't carry tags

        tags = after["tags_all"] if "tags_all" in after else after["tags"]
        value = tags.get(REQUIRED_TAG) if isinstance(tags, dict) else None
        if not (isinstance(value, str) and value.strip()):
            missing.add(resource.get("address") or f"<resource_changes[{index}]: no address>")
    return sorted(missing)


def check_plan(plan_path: str) -> int:
    """
    Returns an exit code: 0 if every taggable resource being created/changed has a non-blank
    `landlord_account_id`, non-zero otherwise.
    """
    try:
        with open(plan_path, "rb") as f:
            raw = f.read()
        plan = json.loads(raw)
    except (OSError, ValueError) as e:
        print(f"ERROR: could not read plan {plan_path}: {e}", file=sys.stderr)
        return 2
    if not isinstance(plan, dict):
        print(f"ERROR: {plan_path} is not a terraform plan (expected a JSON object)", file=sys.stderr)
        return 2

    # Idempotency key: the plan's content hash. Same bytes in -> same output and exit code.
    print(f"plan sha256: {hashlib.sha256(raw).hexdigest()}")

    missing = find_missing_tags(plan)
    if missing:
        print(f"FAIL: {len(missing)} resource(s) missing a non-blank '{REQUIRED_TAG}' tag:")
        for address in missing:
            print(f"  - {address}")
        return 1

    print(f"OK: every taggable resource being created or updated has '{REQUIRED_TAG}'.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python scripts/cost_tag_check.py <plan.json>", file=sys.stderr)
        sys.exit(2)
    sys.exit(check_plan(sys.argv[1]))
