import logging
from datetime import datetime, timezone
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.auth.dependencies import CurrentUser, get_current_user, require_roles
from app.database.supabase_client import supabase
from app.schemas.approval import ApprovalDecision

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Approvals"])


@router.get("/approvals/")
def list_approvals(
    status: Literal["pending", "approved", "edited", "rejected"] | None = None,
    current_user: CurrentUser = Depends(get_current_user),
):
    try:
        query = supabase.table("approvals").select("*")
        if status:
            query = query.eq("status", status)
        response = query.order("created_at", desc=True).execute()
        return {"success": True, "data": response.data or []}
    except Exception:
        logger.exception("Approval list retrieval failed")
        raise HTTPException(status_code=500, detail="Unable to retrieve approvals")


@router.post("/leads/{lead_id}/approval")
def decide_approval(
    lead_id: UUID,
    decision: ApprovalDecision,
    current_user: CurrentUser = Depends(
        require_roles("admin", "sales_manager")
    ),
):
    if decision.action == "edit" and not (decision.edited_text or "").strip():
        raise HTTPException(
            status_code=422,
            detail="edited_text is required when action is 'edit'",
        )

    try:
        existing = (
            supabase
            .table("approvals")
            .select("*")
            .eq("lead_id", str(lead_id))
            .limit(1)
            .execute()
        )
        if not existing.data:
            raise HTTPException(status_code=404, detail="Approval not found")

        approval = existing.data[0]
        status_by_action = {
            "approve": "approved",
            "edit": "edited",
            "reject": "rejected",
        }
        update_data = {
            "status": status_by_action[decision.action],
            "reviewed_at": datetime.now(timezone.utc).isoformat(),
            "reviewed_by": current_user["id"],
        }
        if decision.action == "edit":
            update_data["edited_text"] = decision.edited_text.strip()

        updated_approval = (
            supabase
            .table("approvals")
            .update(update_data)
            .eq("id", approval["id"])
            .execute()
        )
        if not updated_approval.data:
            raise RuntimeError("Approval update returned no row")

        updated_lead = (
            supabase
            .table("leads")
            .update({"status": status_by_action[decision.action]})
            .eq("id", str(lead_id))
            .execute()
        )
        if not updated_lead.data:
            raise RuntimeError("Lead status update returned no row")

        return {
            "success": True,
            "message": "Approval decision saved; no email was sent.",
            "approval": updated_approval.data[0],
            "lead": updated_lead.data[0],
        }
    except HTTPException:
        raise
    except Exception:
        logger.exception("Approval decision failed")
        raise HTTPException(status_code=500, detail="Unable to save approval decision")