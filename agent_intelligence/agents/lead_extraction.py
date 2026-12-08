from pydantic import ValidationError
from google import genai
from google.genai import types

from agent_intelligence.config import GEMINI_API_KEY
from agent_intelligence.schemas.lead import ExtractedLead


class LeadExtractionError(Exception):
    """Base error for lead extraction failures."""


class GeminiLeadExtractionError(LeadExtractionError):
    """Raised when the Gemini API request fails."""


class InvalidLeadExtractionError(LeadExtractionError):
    """Raised when Gemini returns data that does not match ExtractedLead."""


def extract_lead(raw_message: str) -> ExtractedLead:
    """Extract and validate lead fields from an unstructured message."""
    if not isinstance(raw_message, str) or not raw_message.strip():
        raise LeadExtractionError("A non-empty lead message is required.")

    client = genai.Client(api_key=GEMINI_API_KEY)
    prompt = (
        "Extract the lead details from the following unstructured message. "
        "Use null for information that is not present. Do not invent values.\n\n"
        f"Lead message:\n{raw_message}"
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ExtractedLead,
                temperature=0,
            ),
        )
    except Exception:
        raise GeminiLeadExtractionError(
            "The Gemini lead extraction API request failed."
        ) from None

    parsed = getattr(response, "parsed", None)
    if parsed is not None:
        try:
            if isinstance(parsed, ExtractedLead):
                return parsed
            return ExtractedLead.model_validate(parsed)
        except ValidationError:
            raise InvalidLeadExtractionError(
                "Gemini returned an invalid lead extraction."
            ) from None

    response_text = getattr(response, "text", None)
    if not response_text:
        raise InvalidLeadExtractionError(
            "Gemini returned no valid lead extraction."
        )

    try:
        return ExtractedLead.model_validate_json(response_text)
    except ValidationError:
        raise InvalidLeadExtractionError(
            "Gemini returned an invalid lead extraction."
        ) from None