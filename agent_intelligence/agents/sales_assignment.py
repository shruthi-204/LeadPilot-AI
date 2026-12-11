from collections.abc import Sequence

from agent_intelligence.schemas.lead import ExtractedLead
from agent_intelligence.schemas.pipeline import AssignmentInfo
from agent_intelligence.schemas.qualification import QualificationResult
from agent_intelligence.schemas.sales_representative import SalesRepresentative
from agent_intelligence.services.representative_data import DUMMY_REPRESENTATIVES


def assign_sales_representative(
    lead: ExtractedLead,
    qualification: QualificationResult,
    representatives: Sequence[SalesRepresentative] | None = None,
) -> AssignmentInfo:
    """
    Assign an extracted lead to an active representative by industry.

    Industry matching is case-insensitive. When more than one representative
    matches, representatives are selected deterministically by
    representative_id.

    Args:
        lead: The extracted lead to assign.
        qualification: The qualification result for the lead.
        representatives: Optional representative records. Defaults to
            DUMMY_REPRESENTATIVES.

    Returns:
        AssignmentInfo containing the assignment status and representative data.

    Raises:
        TypeError: If lead or qualification is an invalid model instance.
    """
    if not isinstance(lead, ExtractedLead):
        raise TypeError("lead must be an ExtractedLead object.")

    if not isinstance(qualification, QualificationResult):
        raise TypeError(
            "qualification must be a QualificationResult object."
        )

    available_representatives = (
        DUMMY_REPRESENTATIVES
        if representatives is None
        else representatives
    )

    lead_industry = (
        lead.industry.strip().casefold()
        if lead.industry and lead.industry.strip()
        else None
    )

    if lead_industry is None:
        return AssignmentInfo(status="unassigned")

    matches = []
    for representative in available_representatives:
        if not isinstance(representative, SalesRepresentative):
            continue
        if not representative.is_active:
            continue
        if representative.industries is None:
            continue

        representative_industries = {
            industry.strip().casefold()
            for industry in representative.industries
            if industry and industry.strip()
        }
        if lead_industry in representative_industries:
            matches.append(representative)

    if not matches:
        return AssignmentInfo(status="unassigned")

    selected = min(matches, key=lambda representative: representative.representative_id)

    return AssignmentInfo(
        representative_id=selected.representative_id,
        representative_name=selected.name,
        status="assigned",
    )
