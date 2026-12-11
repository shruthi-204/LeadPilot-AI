from agent_intelligence.agents.lead_extraction import extract_lead as extract_lead_from_agent
from agent_intelligence.schemas.lead import ExtractedLead


def extract_lead(raw_text: str) -> ExtractedLead:
    """Compatibility wrapper for the main lead extraction agent."""
    return extract_lead_from_agent(raw_text)
