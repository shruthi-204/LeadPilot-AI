import re
from collections.abc import Mapping, Sequence
from typing import Any

from agent_intelligence.schemas.lead import ExtractedLead
from agent_intelligence.schemas.pipeline import DuplicateInfo


def _normalize_email(email: str | None) -> str | None:
    """Normalize an email address for case-insensitive matching."""
    if not isinstance(email, str) or not email.strip():
        return None

    normalized = email.strip().casefold()
    return normalized or None


def _normalize_phone(phone: str | None) -> str | None:
    """Normalize a phone number by removing common formatting characters."""
    if not isinstance(phone, str) or not phone.strip():
        return None

    normalized = re.sub(r"\D", "", phone.strip())
    return normalized if len(normalized) >= 7 else None


def _normalize_text(value: str | None) -> str | None:
    """Normalize text for case-insensitive matching."""
    if not isinstance(value, str) or not value.strip():
        return None

    normalized = " ".join(value.split()).casefold()
    return normalized or None


def _get_record_lead(record: Mapping[str, Any]) -> ExtractedLead | Mapping[str, Any]:
    """Get lead information from a nested or direct lead record."""
    for key in ("lead", "lead_info", "extracted_lead"):
        nested = record.get(key)
        if isinstance(nested, ExtractedLead):
            return nested
        if isinstance(nested, Mapping):
            return nested

    if all(
        key in record
        for key in ("name", "email", "phone", "company")
    ):
        return record

    lead_fields = {
        key: record.get(key)
        for key in (
            "name",
            "email",
            "phone",
            "company",
            "industry",
            "requirements",
            "budget",
            "timeline_days",
            "team_size",
        )
        if key in record
    }
    return lead_fields


def _get_lead_id(record: Mapping[str, Any]) -> str | None:
    """Get a lead ID from common record key names."""
    for key in ("lead_id", "id", "_id"):
        value = record.get(key)
        if value is not None:
            return str(value)
    return None


def _lead_value(
    lead: ExtractedLead | Mapping[str, Any],
    field_name: str,
) -> Any:
    """Read a field from an ExtractedLead or mapping."""
    if isinstance(lead, ExtractedLead):
        return getattr(lead, field_name, None)
    return lead.get(field_name)


def detect_duplicate(
    incoming_lead: ExtractedLead,
    existing_leads: Sequence[Mapping[str, Any]],
) -> DuplicateInfo:
    """
    Detect whether an incoming lead matches an existing lead record.

    Matching is performed by case-insensitive email, normalized phone,
    or matching company and contact names. Missing values are never
    considered matches.

    Args:
        incoming_lead: The lead to compare against existing records.
        existing_leads: Lead records containing a lead ID and lead information.

    Returns:
        Validated DuplicateInfo containing the duplicate status and lead ID.

    Raises:
        TypeError: If incoming_lead is not an ExtractedLead.
    """
    if not isinstance(incoming_lead, ExtractedLead):
        raise TypeError("incoming_lead must be an ExtractedLead object.")

    incoming_email = _normalize_email(incoming_lead.email)
    incoming_phone = _normalize_phone(incoming_lead.phone)
    incoming_company = _normalize_text(incoming_lead.company)
    incoming_name = _normalize_text(incoming_lead.name)

    for record in existing_leads:
        if not isinstance(record, Mapping):
            continue

        lead_id = _get_lead_id(record)
        if lead_id is None:
            continue

        existing_lead = _get_record_lead(record)

        existing_email = _normalize_email(_lead_value(existing_lead, "email"))
        if incoming_email and existing_email and incoming_email == existing_email:
            return DuplicateInfo(
                is_duplicate=True,
                existing_lead_id=lead_id,
                match_reason="email_match",
            )

        existing_phone = _normalize_phone(_lead_value(existing_lead, "phone"))
        if incoming_phone and existing_phone and incoming_phone == existing_phone:
            return DuplicateInfo(
                is_duplicate=True,
                existing_lead_id=lead_id,
                match_reason="phone_match",
            )

        existing_company = _normalize_text(_lead_value(existing_lead, "company"))
        existing_name = _normalize_text(_lead_value(existing_lead, "name"))
        if (
            incoming_company
            and existing_company
            and incoming_name
            and existing_name
            and incoming_company == existing_company
            and incoming_name == existing_name
        ):
            return DuplicateInfo(
                is_duplicate=True,
                existing_lead_id=lead_id,
                match_reason="company_name_match",
            )

    return DuplicateInfo(
        is_duplicate=False,
        existing_lead_id=None,
        match_reason=None,
    )
