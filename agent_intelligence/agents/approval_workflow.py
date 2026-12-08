from typing import Literal, NamedTuple

from agent_intelligence.schemas.pipeline import ApprovalInfo, FollowUpInfo


class ApprovalResult(NamedTuple):
    follow_up: FollowUpInfo
    approval: ApprovalInfo


def process_follow_up_approval(
    follow_up: FollowUpInfo,
    approval: ApprovalInfo,
    reviewer: str,
    decision: Literal["approved", "rejected"],
) -> ApprovalResult:
    """
    Process a human approval decision for a generated follow-up draft.

    This function only updates Pydantic models; it does not send email.
    """
    if not isinstance(follow_up, FollowUpInfo):
        raise ValueError("follow_up must be a FollowUpInfo object.")

    if not isinstance(approval, ApprovalInfo):
        raise ValueError("approval must be an ApprovalInfo object.")

    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("reviewer cannot be empty or whitespace.")

    normalized_reviewer = reviewer.strip()

    if decision not in ("approved", "rejected"):
        raise ValueError("decision must be either 'approved' or 'rejected'.")

    if approval.status in ("approved", "rejected"):
        raise ValueError("A final approval decision has already been recorded.")

    if follow_up.status != "pending_approval":
        raise ValueError(
            "Only a follow-up with status 'pending_approval' can be processed."
        )

    if not follow_up.subject or not follow_up.subject.strip():
        raise ValueError("The follow-up draft has no generated subject.")

    if not follow_up.body or not follow_up.body.strip():
        raise ValueError("The follow-up draft has no generated body.")

    updated_follow_up = follow_up.model_copy(
        update={
            "subject": follow_up.subject.strip(),
            "body": follow_up.body.strip(),
            "status": decision,
        }
    )
    updated_approval = approval.model_copy(
        update={
            "status": decision,
            "approved_by": normalized_reviewer,
        }
    )

    return ApprovalResult(
        follow_up=updated_follow_up,
        approval=updated_approval,
    )
