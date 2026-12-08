
from typing import Optional, Literal
from pydantic import BaseModel, Field

from .lead import ExtractedLead
from .qualification import QualificationResult


class DuplicateInfo(BaseModel):
    is_duplicate: bool = False
    existing_lead_id: Optional[str] = None
    match_reason: Optional[str] = None
    check_status: Literal["pending", "succeeded", "failed"] = "pending"


class AssignmentInfo(BaseModel):
    representative_id: Optional[str] = None
    representative_name: Optional[str] = None
    status: Literal["assigned", "unassigned", "pending"] = "pending"


class FollowUpInfo(BaseModel):
    subject: Optional[str] = None
    body: Optional[str] = None
    status: Literal[
        "not_generated",
        "pending_approval",
        "approved",
        "rejected"
    ] = "not_generated"


class ApprovalInfo(BaseModel):
    required: bool = True
    status: Literal["pending", "approved", "rejected"] = "pending"
    approved_by: Optional[str] = None


class PipelineResponse(BaseModel):
    lead_id: str
    status: str
    lead: Optional[ExtractedLead] = None
    qualification: Optional[QualificationResult] = None
    duplicate: DuplicateInfo = DuplicateInfo()
    assignment: AssignmentInfo = AssignmentInfo()
    follow_up: FollowUpInfo = FollowUpInfo()
    approval: ApprovalInfo = ApprovalInfo()
    errors: list[str] = Field(default_factory=list)
