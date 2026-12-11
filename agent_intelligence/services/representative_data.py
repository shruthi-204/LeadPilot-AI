from agent_intelligence.schemas.sales_representative import SalesRepresentative


# Temporary test data; this will eventually be replaced by representative
# records from the backend.
DUMMY_REPRESENTATIVES = [
    SalesRepresentative(
        representative_id="R001",
        name="Alex",
        is_active=True,
        industries=["Technology", "Software"],
    ),
    SalesRepresentative(
        representative_id="R002",
        name="Sarah",
        is_active=True,
        industries=["Healthcare", "Medical"],
    ),
    SalesRepresentative(
        representative_id="R003",
        name="David",
        is_active=True,
        industries=["Finance", "Banking"],
    ),
    SalesRepresentative(
        representative_id="R004",
        name="Emma",
        is_active=True,
        industries=["Retail", "E-commerce"],
    ),
    SalesRepresentative(
        representative_id="R005",
        name="John",
        is_active=False,
        industries=["Technology", "Software"],
    ),
]
