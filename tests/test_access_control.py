"""
Write tests here proving:
  1. A PropertyManager scoped to la-001 (pm-001) is DENIED access to la-002's tenant's
     screening report (rep-002).
  2. The same PropertyManager (pm-001) IS allowed access to their own account's screening
     report (rep-001).

Use the `property_managers`, `properties`, `tenants`, and `screening_reports` fixtures from
conftest.py — don't re-invent the seed data here.
"""
import pytest

from app.access_control import can_access_screening_report
from app.models import Property, PropertyManager, ScreeningReport, Tenant


def by_id(records, record_id):
    return next(r for r in records if r.id == record_id)


# --- Required: the cross-account case, using the seed data -----------------------------------


def test_pm_is_denied_a_report_from_another_landlord_account(
    property_managers, properties, tenants, screening_reports
):
    pm_001 = by_id(property_managers, "pm-001")  # la-001
    rep_002 = by_id(screening_reports, "rep-002")  # ten-002 -> prop-002 -> la-002

    assert can_access_screening_report(pm_001, rep_002, properties=properties, tenants=tenants) is False


def test_pm_is_allowed_a_report_in_their_own_landlord_account(
    property_managers, properties, tenants, screening_reports
):
    pm_001 = by_id(property_managers, "pm-001")  # la-001
    rep_001 = by_id(screening_reports, "rep-001")  # ten-001 -> prop-001 -> la-001

    assert can_access_screening_report(pm_001, rep_001, properties=properties, tenants=tenants) is True


# --- Every manager against every seeded report ------------------------------------------------
# pm-001 must also reach rep-003: la-001 owns two properties (prop-001 and prop-003), so access
# is decided by the landlord account, not by a single property.


@pytest.mark.parametrize(
    "pm_id, report_id, expected",
    [
        ("pm-001", "rep-001", True),
        ("pm-001", "rep-002", False),
        ("pm-001", "rep-003", True),
        ("pm-002", "rep-001", False),
        ("pm-002", "rep-002", True),
        ("pm-002", "rep-003", False),
    ],
)
def test_access_matrix_for_seed_data(
    pm_id, report_id, expected, property_managers, properties, tenants, screening_reports
):
    pm = by_id(property_managers, pm_id)
    report = by_id(screening_reports, report_id)

    assert can_access_screening_report(pm, report, properties=properties, tenants=tenants) is expected


# --- Fail closed, using in-memory test doubles --------------------------------------------------

PM = PropertyManager(id="pm-x", name="Test PM", landlord_account_id="la-001")
PROPERTY = Property(id="prop-x", landlord_account_id="la-001", address="1 Test St")
TENANT = Tenant(id="ten-x", name="Test Tenant", property_id="prop-x")
REPORT = ScreeningReport(id="rep-x", tenant_id="ten-x", ssn_last4="0000", credit_score=700)


def test_double_setup_is_allowed():
    """Control case: the doubles below only fail because of the one thing each test breaks."""
    assert can_access_screening_report(PM, REPORT, properties=[PROPERTY], tenants=[TENANT]) is True


def test_denied_when_tenant_is_missing():
    assert can_access_screening_report(PM, REPORT, properties=[PROPERTY], tenants=[]) is False


def test_denied_when_property_is_missing():
    assert can_access_screening_report(PM, REPORT, properties=[], tenants=[TENANT]) is False


def test_denied_when_tenant_id_is_ambiguous():
    other_property = Property(id="prop-y", landlord_account_id="la-002", address="2 Other St")
    duplicate = Tenant(id="ten-x", name="Same ID", property_id="prop-y")

    assert (
        can_access_screening_report(
            PM, REPORT, properties=[PROPERTY, other_property], tenants=[TENANT, duplicate]
        )
        is False
    )


def test_denied_when_property_id_is_ambiguous():
    duplicate = Property(id="prop-x", landlord_account_id="la-002", address="Same ID")

    assert (
        can_access_screening_report(PM, REPORT, properties=[PROPERTY, duplicate], tenants=[TENANT])
        is False
    )


@pytest.mark.parametrize("blank", ["", "   "])
def test_blank_landlord_ids_never_match_each_other(blank):
    pm = PropertyManager(id="pm-x", name="Test PM", landlord_account_id=blank)
    prop = Property(id="prop-x", landlord_account_id=blank, address="1 Test St")

    assert can_access_screening_report(pm, REPORT, properties=[prop], tenants=[TENANT]) is False


def test_matching_tenant_or_property_ids_do_not_grant_access():
    """Only landlord_account_id gates access, even if other IDs happen to line up."""
    pm = PropertyManager(id="prop-x", name="Test PM", landlord_account_id="la-002")

    assert can_access_screening_report(pm, REPORT, properties=[PROPERTY], tenants=[TENANT]) is False


def test_non_property_manager_actor_is_denied():
    assert can_access_screening_report(TENANT, REPORT, properties=[PROPERTY], tenants=[TENANT]) is False
