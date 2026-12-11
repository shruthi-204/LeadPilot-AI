import logging

from fastapi import APIRouter, Depends, HTTPException

from app.auth.dependencies import CurrentUser, get_current_user, require_roles
from app.database.supabase_client import supabase
from app.schemas.sales_rep import SalesRepCreate

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sales-reps", tags=["Sales Reps"])


@router.get("/")
def list_sales_reps(current_user: CurrentUser = Depends(get_current_user)):
    try:
        response = (
            supabase
            .table("sales_reps")
            .select("*")
            .order("name")
            .execute()
        )
        return {"success": True, "data": response.data or []}
    except Exception:
        logger.exception("Sales rep list retrieval failed")
        raise HTTPException(status_code=500, detail="Unable to retrieve sales reps")


@router.post("/")
def create_sales_rep(
    sales_rep: SalesRepCreate,
    current_user: CurrentUser = Depends(require_roles("admin")),
):
    try:
        response = (
            supabase
            .table("sales_reps")
            .insert(sales_rep.model_dump())
            .execute()
        )
        return {
            "success": True,
            "message": "Sales rep created successfully",
            "data": response.data[0],
        }
    except Exception:
        logger.exception("Sales rep creation failed")
        raise HTTPException(status_code=500, detail="Unable to create sales rep")
