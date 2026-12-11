
from typing import Literal
from pydantic import BaseModel, Field


class QualificationResult(BaseModel):
    """Stores the lead qualification decision."""

    priority: Literal["high", "medium", "low"]

    score: int = Field(ge=0, le=5)

    missing_fields: list[str] = Field(default_factory=list)

    reason: str

    is_qualified: bool = True
