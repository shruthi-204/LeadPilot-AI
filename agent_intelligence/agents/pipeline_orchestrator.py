from collections.abc import Mapping, Sequence
from typing import Any

from agent_intelligence.agents.duplicate_detector import detect_duplicate
from agent_intelligence.agents.follow_up_generator import generate_follow_up
from agent_intelligence.agents.lead_extraction import extract_lead
from agent_intelligence.agents.sales_assignment import assign_sales_representative
from agent_intelligence.rules.qualification import qualify_lead
from agent_intelligence.schemas.pipeline import (
    ApprovalInfo,
    AssignmentInfo,
    DuplicateInfo,
    FollowUpInfo,
    PipelineResponse,
)
from agent_intelligence.schemas.sales_representative import SalesRepresentative


def run_lead_pipeline(
    raw_lead_text: str,
    lead_id: str,
    existing_leads: Sequence[Mapping[str, Any]],
    representatives: Sequence[SalesRepresentative],
) -> PipelineResponse:
    """
    Run extraction, qualification, duplicate detection, assignment,
    and follow-up generation without sending or approving email.
    """
    if not isinstance(lead_id, str) or not lead_id.strip():
        raise ValueError("lead_id cannot be empty or whitespace.")

    if not isinstance(raw_lead_text, str) or not raw_lead_text.strip():
        raise ValueError("raw_lead_text cannot be empty or whitespace.")

    lead_id = lead_id.strip()

    try:
        lead = extract_lead(raw_lead_text)
    except Exception as exc:
        return PipelineResponse(
            lead_id=lead_id,
            status="extraction_failed",
            lead=None,
            duplicate=DuplicateInfo(check_status="pending"),
            assignment=AssignmentInfo(status="pending"),
            follow_up=FollowUpInfo(status="not_generated"),
            approval=ApprovalInfo(status="pending"),
            errors=[f"Lead extraction failed: {exc}"],
        )

    try:
        qualification = qualify_lead(lead)
    except Exception as exc:
        return PipelineResponse(
            lead_id=lead_id,
            status="qualification_failed",
            lead=lead,
            duplicate=DuplicateInfo(check_status="pending"),
            assignment=AssignmentInfo(status="pending"),
            follow_up=FollowUpInfo(status="not_generated"),
            approval=ApprovalInfo(status="pending"),
            errors=[f"Lead qualification failed: {exc}"],
        )

    try:
        duplicate = detect_duplicate(lead, existing_leads)
        if not isinstance(duplicate, DuplicateInfo):
            raise TypeError(
                "Duplicate check must return a DuplicateInfo object."
            )
        duplicate = duplicate.model_copy(update={"check_status": "succeeded"})
    except Exception as exc:
        return PipelineResponse(
            lead_id=lead_id,
            status="duplicate_check_failed",
            lead=lead,
            qualification=qualification,
            duplicate=DuplicateInfo(
                is_duplicate=False,
                existing_lead_id=None,
                match_reason=None,
                check_status="failed",
            ),
            assignment=AssignmentInfo(status="pending"),
            follow_up=FollowUpInfo(status="not_generated"),
            approval=ApprovalInfo(status="pending"),
            errors=[f"Duplicate check failed: {exc}"],
        )

    if duplicate.is_duplicate:
        return PipelineResponse(
            lead_id=lead_id,
            status="duplicate",
            lead=lead,
            qualification=qualification,
            duplicate=duplicate,
            assignment=AssignmentInfo(status="pending"),
            follow_up=FollowUpInfo(status="not_generated"),
            approval=ApprovalInfo(status="pending"),
            errors=[],
        )

    try:
        assignment = assign_sales_representative(
            lead,
            qualification,
            representatives,
        )
    except Exception as exc:
        assignment = AssignmentInfo(status="unassigned")
        assignment_errors = [
            f"Sales representative assignment failed: {exc}",
        ]
    else:
        assignment_errors = []

    try:
        follow_up = generate_follow_up(lead, qualification)
    except Exception as exc:
        return PipelineResponse(
            lead_id=lead_id,
            status="follow_up_generation_failed",
            lead=lead,
            qualification=qualification,
            duplicate=duplicate,
            assignment=assignment,
            follow_up=FollowUpInfo(status="not_generated"),
            approval=ApprovalInfo(status="pending"),
            errors=assignment_errors
            + [f"Follow-up generation failed: {exc}"],
        )

    follow_up = follow_up.model_copy(update={"status": "pending_approval"})

    return PipelineResponse(
        lead_id=lead_id,
        status="completed",
        lead=lead,
        qualification=qualification,
        duplicate=duplicate,
        assignment=assignment,
        follow_up=follow_up,
        approval=ApprovalInfo(
            required=True,
            status="pending",
            approved_by=None,
        ),
        errors=assignment_errors,
    )