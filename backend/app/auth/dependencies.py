import logging
from typing import TypedDict

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database.supabase_client import supabase

logger = logging.getLogger(__name__)
bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(TypedDict):
    id: str
    email: str | None
    role: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(
            status_code=401,
            detail="Bearer token required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        auth_response = supabase.auth.get_user(credentials.credentials)
        user = auth_response.user
    except Exception as exc:
        logger.warning("Supabase token validation failed (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        profile_response = (
            supabase
            .table("profiles")
            .select("role")
            .eq("id", str(user.id))
            .limit(1)
            .execute()
        )
    except Exception:
        logger.exception("User profile lookup failed")
        raise HTTPException(status_code=500, detail="Unable to load user profile")

    if not profile_response.data:
        raise HTTPException(status_code=403, detail="User profile not found")

    return {
        "id": str(user.id),
        "email": user.email,
        "role": profile_response.data[0]["role"],
    }


def require_roles(*allowed_roles: str):
    def role_dependency(
        current_user: CurrentUser = Depends(get_current_user),
    ) -> CurrentUser:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(status_code=403, detail="Insufficient role")
        return current_user

    return role_dependency