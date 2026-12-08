
from agent_intelligence.schemas.lead import ExtractedLead
from agent_intelligence.schemas.qualification import QualificationResult


def qualify_lead(lead: ExtractedLead) -> QualificationResult:
    """
    Evaluate a lead using predefined business rules.
    """

    score = 0
    missing_fields = []

    # Rule 1: Budget provided
    if lead.budget is not None:
        score += 1
    else:
        missing_fields.append("budget")

    # Rule 2: Timeline within 30 days
    if lead.timeline_days is not None:
        if lead.timeline_days <= 30:
            score += 2
    else:
        missing_fields.append("timeline")

    # Rule 3: Team size of 10 or more
    if lead.team_size is not None:
        if lead.team_size >= 10:
            score += 1
    else:
        missing_fields.append("team_size")

    # Rule 4: Clear business requirement
    if lead.requirements and lead.requirements.strip():
        score += 1
    else:
        missing_fields.append("requirements")

    # Determine priority
    if score >= 4:
        priority = "high"
    elif score >= 2:
        priority = "medium"
    else:
        priority = "low"

    return QualificationResult(
        priority=priority,
        score=score,
        missing_fields=missing_fields,
        reason=f"Lead received a score of {score}/5 based on available information.",
        is_qualified=True
    )
