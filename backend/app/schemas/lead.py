
from pydantic import BaseModel, EmailStr, Field


class LeadCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    company: str | None = Field(
        default=None,
        max_length=150
    )

    message: str = Field(
        min_length=5,
        max_length=2000
    )
