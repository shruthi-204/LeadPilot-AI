import pytest

from agent_intelligence.agents.approval_workflow import (
    process_follow_up_approval,
)
from agent_intelligence.schemas.pipeline import ApprovalInfo, FollowUpInfo


def make_pending_follow_up(
    subject: str | None = "Follow up on your sales automation request",
    body: str | None = "Thank you for contacting us. We would like to learn more.",
) -> FollowUpInfo:
    return FollowUpInfo(
        subject=subject,
        body=body,
        status="pending_approval",
    )


def test_valid_approval_updates_both_statuses_and_reviewer():
    follow_up = make_pending_follow_up()
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    result = process_follow_up_approval(
        follow_up,
        approval,
        reviewer="Rahul",
        decision="approved",
    )

    assert result.follow_up.status == "approved"
    assert result.approval.status == "approved"
    assert result.approval.approved_by == "Rahul"


def test_valid_rejection_updates_both_statuses_and_reviewer():
    follow_up = make_pending_follow_up()
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    result = process_follow_up_approval(
        follow_up,
        approval,
        reviewer="Priya",
        decision="rejected",
    )

    assert result.follow_up.status == "rejected"
    assert result.approval.status == "rejected"
    assert result.approval.approved_by == "Priya"


def test_empty_reviewer_raises_value_error():
    follow_up = make_pending_follow_up()
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    with pytest.raises(ValueError):
        process_follow_up_approval(
            follow_up,
            approval,
            reviewer="   ",
            decision="approved",
        )


def test_missing_subject_raises_value_error():
    follow_up = make_pending_follow_up(subject=None)
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    with pytest.raises(ValueError):
        process_follow_up_approval(
            follow_up,
            approval,
            reviewer="Rahul",
            decision="approved",
        )


def test_missing_body_raises_value_error():
    follow_up = make_pending_follow_up(body=None)
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    with pytest.raises(ValueError):
        process_follow_up_approval(
            follow_up,
            approval,
            reviewer="Rahul",
            decision="approved",
        )


def test_follow_up_not_pending_approval_raises_value_error():
    follow_up = make_pending_follow_up()
    follow_up = follow_up.model_copy(update={"status": "not_generated"})
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    with pytest.raises(ValueError):
        process_follow_up_approval(
            follow_up,
            approval,
            reviewer="Rahul",
            decision="approved",
        )


def test_repeated_decision_raises_value_error():
    follow_up = make_pending_follow_up()
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    first_result = process_follow_up_approval(
        follow_up,
        approval,
        reviewer="Rahul",
        decision="approved",
    )

    with pytest.raises(ValueError):
        process_follow_up_approval(
            first_result.follow_up,
            first_result.approval,
            reviewer="Priya",
            decision="rejected",
        )


def test_original_models_remain_unchanged():
    follow_up = make_pending_follow_up()
    approval = ApprovalInfo(required=True, status="pending", approved_by=None)

    process_follow_up_approval(
        follow_up,
        approval,
        reviewer="Rahul",
        decision="approved",
    )

    assert follow_up.status == "pending_approval"
    assert follow_up.subject == "Follow up on your sales automation request"
    assert follow_up.body == "Thank you for contacting us. We would like to learn more."
    assert approval.status == "pending"
    assert approval.approved_by is None
