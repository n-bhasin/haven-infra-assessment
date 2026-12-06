"""
B2, part 1 — implement can_access_screening_report().

Read README.md's domain model first. A ScreeningReport belongs to a Tenant, a Tenant belongs to
a Property, and a Property belongs to a LandlordAccount. A PropertyManager is scoped to exactly
one LandlordAccount.

Work out from that hierarchy which boundary actually gates access to a ScreeningReport.
"""
from typing import Optional, Sequence, TypeVar
from app.models import PropertyManager, ScreeningReport, Property, Tenant

T = TypeVar("T", Property, Tenant)


def _present(value: object) -> bool:
    """True for a non-blank string. A blank ID must never match another blank ID."""
    return isinstance(value, str) and value.strip() != ""


def _find_one(records: Sequence[T], record_id: str) -> Optional[T]:
    """Return the only record with this id. Missing or duplicated (ambiguous) -> None."""
    matches = [r for r in records if r.id == record_id]
    return matches[0] if len(matches) == 1 else None

def can_access_screening_report(
    actor: PropertyManager,
    report: ScreeningReport,
    *,
    properties: list[Property],
    tenants: list[Tenant],
) -> bool:
    """
    actor: the PropertyManager requesting access
    report: the ScreeningReport they're trying to view
    properties: all known Property records
    tenants: all known Tenant records

    Return True if actor may view report, False otherwise. Fail closed — if anything needed to
    make this determination is missing (tenant not found, property not found), return False.
    """
    if not isinstance(actor, PropertyManager) or not isinstance(report, ScreeningReport):
        return False
    if not _present(actor.landlord_account_id):
        return False

    tenant = _find_one(tenants, report.tenant_id)
    if tenant is None:
        return False

    prop = _find_one(properties, tenant.property_id)
    if prop is None or not _present(prop.landlord_account_id):
        return False

    # Ownership is read at check time (ASK.md, question 2).
    return prop.landlord_account_id == actor.landlord_account_id
