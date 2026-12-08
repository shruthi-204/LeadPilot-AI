
import logging

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import CurrentUser, get_current_user
from app.database.supabase_client import supabase
from app.schemas.lead import LeadCreate
from app.services.agent_service import analyze_lead

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/leads",
    tags=["Leads"]
)


@router.post("/")
def create_lead(
    lead: LeadCreate,
    current_user: CurrentUser = Depends(get_current_user),
):

    try:
        enquiry = lead.model_dump(mode="json")
        analysis = analyze_lead(enquiry)
        lead_response = (
            supabase
            .table("leads")
            .insert({
                **enquiry,
                "extracted_data": analysis["extracted_data"],
                "priority": analysis["priority"],
                "missing_info": analysis["missing_info"],
                "followup_draft": analysis["followup_draft"],
                "status": "new",
                "created_by": current_user["id"],
            })
            .execute()
        )
        if not lead_response.data:
            raise RuntimeError("Lead insert returned no row")
        lead_record = lead_response.data[0]
        lead_id = str(lead_record["id"])
        rep_id = analysis["recommended_rep_id"]

        assignment_response = (
            supabase
            .table("lead_assignments")
            .insert({
                "lead_id": lead_id,
                "sales_rep_id": rep_id,
                "reason": analysis["assignment_reason"],
            })
            .execute()
        )
        if not assignment_response.data:
            raise RuntimeError("Lead assignment insert returned no row")

        rep_response = (
            supabase
            .table("sales_reps")
            .select("current_load")
            .eq("id", rep_id)
            .limit(1)
            .execute()
        )
        if not rep_response.data:
            raise RuntimeError("Recommended sales representative was not found")
        current_load = rep_response.data[0].get("current_load") or 0
        supabase.table("sales_reps").update(
            {"current_load": current_load + 1}
        ).eq("id", rep_id).execute()

        approval_response = (
            supabase
            .table("approvals")
            .insert({
                "lead_id": lead_id,
                "draft_text": analysis["followup_draft"],
                "status": "pending",
            })
            .execute()
        )
        if not approval_response.data:
            raise RuntimeError("Approval insert returned no row")

        log_records = [
            {"lead_id": lead_id, **log}
            for log in analysis["logs"]
        ]
        logs_response = (
            supabase
            .table("agent_logs")
            .insert(log_records)
            .execute()
        )

        return {
            "success": True,
            "message": "Lead analyzed and saved; follow-up draft is awaiting approval.",
            "data": lead_record,
            "analysis": analysis,
            "assignment": assignment_response.data[0],
            "approval": approval_response.data[0],
            "logs": logs_response.data or [],
        }

    except Exception:
        logger.exception("Lead creation failed")
        raise HTTPException(
            status_code=500,
            detail="Unable to create lead"
        )


@router.get("/")
def list_leads(current_user: CurrentUser = Depends(get_current_user)):
    try:
        response = (
            supabase
            .table("leads")
            .select("*")
            .order("created_at", desc=True)
            .execute()
        )
        return {"success": True, "data": response.data or []}
    except Exception:
        logger.exception("Lead list retrieval failed")
        raise HTTPException(status_code=500, detail="Unable to retrieve leads")


@router.get("/{lead_id}")
def get_lead(
    lead_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
):
    try:
        response = (
            supabase
            .table("leads")
            .select("*")
            .eq("id", str(lead_id))
            .limit(1)
            .execute()
        )
    except Exception:
        logger.exception("Lead retrieval failed")
        raise HTTPException(status_code=500, detail="Unable to retrieve lead")

    if not response.data:
        raise HTTPException(status_code=404, detail="Lead not found")

    try:
        assignments = (
            supabase
            .table("lead_assignments")
            .select("*")
            .eq("lead_id", str(lead_id))
            .execute()
        )
        approvals = (
            supabase
            .table("approvals")
            .select("*")
            .eq("lead_id", str(lead_id))
            .limit(1)
            .execute()
        )
    except Exception:
        logger.exception("Lead relationship retrieval failed")
        raise HTTPException(status_code=500, detail="Unable to retrieve lead details")

    return {
        "success": True,
        "data": {
            **response.data[0],
            "assignments": assignments.data or [],
            "approval": approvals.data[0] if approvals.data else None,
        },
    }


@router.get("/{lead_id}/logs")
def get_lead_logs(
    lead_id: UUID,
    current_user: CurrentUser = Depends(get_current_user),
):
    try:
        lead = (
            supabase
            .table("leads")
            .select("id")
            .eq("id", str(lead_id))
            .limit(1)
            .execute()
        )
        if not lead.data:
            raise HTTPException(status_code=404, detail="Lead not found")

        logs = (
            supabase
            .table("agent_logs")
            .select("*")
            .eq("lead_id", str(lead_id))
            .order("created_at", desc=True)
            .execute()
        )
        return {"success": True, "data": logs.data or []}
    except HTTPException:
        raise
    except Exception:
        logger.exception("Lead log retrieval failed")
        raise HTTPException(status_code=500, detail="Unable to retrieve lead logs")
