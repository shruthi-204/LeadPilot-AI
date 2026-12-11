from agent_intelligence.rules.qualification import qualify_lead
from agent_intelligence.schemas.lead import ExtractedLead


def test_complete_lead_scores_5_and_is_high_priority():
    lead = ExtractedLead(
        budget=50000,
        timeline_days=30,
        team_size=10,
        requirements="Build a sales pipeline",
    )

    result = qualify_lead(lead)

    assert result.score == 5
    assert result.priority == "high"


def test_lead_with_only_requirements_scores_1_and_is_low_priority():
    lead = ExtractedLead(requirements="Build a sales pipeline")

    result = qualify_lead(lead)

    assert result.score == 1
    assert result.priority == "low"


def test_timeline_greater_than_30_days_does_not_add_timeline_points():
    lead = ExtractedLead(
        budget=50000,
        timeline_days=45,
        team_size=10,
        requirements="Build a sales pipeline",
    )

    result = qualify_lead(lead)

    assert result.score == 3
    assert result.priority == "medium"
    assert "timeline" not in result.missing_fields


def test_missing_budget_timeline_and_team_size():
    lead = ExtractedLead(requirements="Build a sales pipeline")

    result = qualify_lead(lead)

    assert result.score == 1
    assert "budget" in result.missing_fields
    assert "timeline" in result.missing_fields
    assert "team_size" in result.missing_fields
