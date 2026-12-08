from agent_intelligence.agents.sales_assignment import assign_sales_representative
from agent_intelligence.schemas.lead import ExtractedLead
from agent_intelligence.schemas.qualification import QualificationResult


def make_qualification() -> QualificationResult:
    return QualificationResult(
        priority="medium",
        score=3,
        missing_fields=[],
        reason="Test qualification.",
        is_qualified=True,
    )


def test_technology_lead_is_assigned_to_alex():
    lead = ExtractedLead(industry="Technology")

    result = assign_sales_representative(lead, make_qualification())

    assert result.status == "assigned"
    assert result.representative_id == "R001"
    assert result.representative_name == "Alex"


def test_healthcare_lead_is_assigned_to_sarah():
    lead = ExtractedLead(industry="Healthcare")

    result = assign_sales_representative(lead, make_qualification())

    assert result.status == "assigned"
    assert result.representative_id == "R002"
    assert result.representative_name == "Sarah"


def test_finance_lead_is_assigned_to_david():
    lead = ExtractedLead(industry="Finance")

    result = assign_sales_representative(lead, make_qualification())

    assert result.status == "assigned"
    assert result.representative_id == "R003"
    assert result.representative_name == "David"


def test_inactive_representative_is_never_assigned():
    lead = ExtractedLead(industry="Software")

    result = assign_sales_representative(lead, make_qualification())

    assert result.status == "assigned"
    assert result.representative_id == "R001"
    assert result.representative_id != "R005"


def test_missing_industry_returns_unassigned():
    lead = ExtractedLead(industry=None)

    result = assign_sales_representative(lead, make_qualification())

    assert result.status == "unassigned"
    assert result.representative_id is None
    assert result.representative_name is None


def test_unknown_industry_returns_unassigned():
    lead = ExtractedLead(industry="Education")

    result = assign_sales_representative(lead, make_qualification())

    assert result.status == "unassigned"
    assert result.representative_id is None
    assert result.representative_name is None
