from typing import Optional

from pydantic import BaseModel, Field, field_validator


class SalesRepresentative(BaseModel):
    representative_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    is_active: bool = True
    industries: Optional[list[str]] = None

    @field_validator("representative_id", "name")
    @classmethod
    def reject_empty_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Value cannot be empty.")
        return normalized

    @field_validator("industries")
    @classmethod
    def validate_industries(cls, industries: Optional[list[str]]) -> Optional[list[str]]:
        if industries is None:
            return None

        validated_industries = []
        for industry in industries:
            if not isinstance(industry, str) or not industry.strip():
                raise ValueError("Industry names cannot be empty.")
            validated_industries.append(industry.strip())

        return validated_industries
