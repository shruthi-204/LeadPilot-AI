
from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field


class LeadInput(BaseModel):
    """Raw lead information received by the system."""

    source: Literal["web_form", "email"]

    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None

    message: Optional[str] = None

from typing import Optional, Literal
from pydantic import BaseModel, EmailStr, Field


class LeadInput(BaseModel):
    """Raw lead information received by the system."""

    source: Literal["web_form", "email"]

    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None

    message: Optional[str] = None

    budget: Optional[float] = Field(default=None, ge=0)
    timeline_days: Optional[int] = Field(default=None, ge=0)
    team_size: Optional[int] = Field(default=None, ge=0)


class ExtractedLead(BaseModel):
    """Normalized lead information extracted by Gemini."""

    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None

    requirements: Optional[str] = None

    budget: Optional[float] = Field(default=None, ge=0)
    timeline_days: Optional[int] = Field(default=None, ge=0)
    team_size: Optional[int] = Field(default=None, ge=0)

    budget: Optional[float] = Field(default=None, ge=0)
    timeline_days: Optional[int] = Field(default=None, ge=0)
    team_size: Optional[int] = Field(default=None, ge=0)


class ExtractedLead(BaseModel):
    """Normalized lead information extracted by Gemini."""

    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    industry: Optional[str] = None

    requirements: Optional[str] = None

    budget: Optional[float] = Field(default=None, ge=0)
    timeline_days: Optional[int] = Field(default=None, ge=0)
    team_size: Optional[int] = Field(default=None, ge=0)
