from app.database.supabase_client import supabase


def analyze_lead(enquiry: dict) -> dict:
    """Return the mock analysis contract used by POST /leads/.

    Input:
        {"name": str, "email": str, "company": str | None, "message": str}

    Output keys:
        extracted_data: dict with the submitted contact fields and buying_signals list
        priority: "High", "Medium", or "Low"
        missing_info: list[str]
        recommended_rep_id: UUID string for an available sales_reps row
        assignment_reason: str
        followup_draft: str (draft only; never sent)
        logs: list of {tool_name, input, output, status} objects for agent_logs
    """
    message = enquiry["message"]
    text = " ".join(
        str(value) for value in (message, enquiry.get("company") or "")
    ).lower()

    high_intent = ("urgent", "asap", "immediately", "this week", "enterprise rollout")
    medium_intent = ("interested", "purchase", "pricing", "demo", "evaluate")
    if any(term in text for term in high_intent):
        priority = "High"
    elif any(term in text for term in medium_intent):
        priority = "Medium"
    else:
        priority = "Low"

    missing_info = []
    if not enquiry.get("company"):
        missing_info.append("company")
    if not any(term in text for term in ("budget", "price", "pricing", "cost")):
        missing_info.append("budget")
    if not any(term in text for term in ("timeline", "by ", "within ", "this week", "this month")):
        missing_info.append("timeline")

    reps_response = (
        supabase
        .table("sales_reps")
        .select("id,name,specialization,current_load,is_available")
        .eq("is_available", True)
        .order("current_load")
        .execute()
    )
    reps = reps_response.data or []
    if not reps:
        raise RuntimeError("No available sales representatives were found")

    specialization_cues = {
        "healthcare": ("healthcare", "hospital", "clinic", "medical"),
        "enterprise": ("enterprise", "large team", "global"),
        "startup": ("startup", "start-up", "seed stage", "early-stage"),
        "small business": ("small business", "local business", "small team"),
    }
    matching_reps = []
    for rep in reps:
        specialization = (rep.get("specialization") or "").lower()
        for category, cues in specialization_cues.items():
            if category in specialization and any(cue in text for cue in cues):
                matching_reps.append(rep)
                break

    candidates = matching_reps or reps
    selected_rep = min(
        candidates,
        key=lambda rep: (rep.get("current_load") or 0, rep.get("name") or ""),
    )
    if matching_reps:
        assignment_reason = (
            f"Matched the enquiry to the "
            f"{selected_rep.get('specialization')} specialization."
        )
    else:
        assignment_reason = (
            "Assigned to an available representative with the lowest current load."
        )

    name = enquiry["name"]
    questions = []
    if "budget" in missing_info:
        questions.append("your approximate budget")
    if "timeline" in missing_info:
        questions.append("your expected timeline")
    followup_draft = (
        f"Hi {name},\n\n"
        "Thank you for reaching out about our sales management software. "
        "We would be happy to learn more about your needs."
    )
    if questions:
        followup_draft += " Could you share " + " and ".join(questions) + "?"
    followup_draft += "\n\nBest,\nLeadPilot AI Sales Team"

    extracted_data = {
        "name": name,
        "email": enquiry["email"],
        "company": enquiry.get("company"),
        "buying_signals": [
            term for term in (*high_intent, *medium_intent) if term in text
        ],
    }
    logs = [
        {
            "tool_name": "mock_lead_analysis",
            "input": {"company": enquiry.get("company"), "message": message},
            "output": {"priority": priority, "missing_info": missing_info},
            "status": "success",
        },
        {
            "tool_name": "mock_rep_match",
            "input": {"available_rep_count": len(reps)},
            "output": {
                "recommended_rep_id": str(selected_rep["id"]),
                "assignment_reason": assignment_reason,
            },
            "status": "success",
        },
    ]

    return {
        "extracted_data": extracted_data,
        "priority": priority,
        "missing_info": missing_info,
        "recommended_rep_id": str(selected_rep["id"]),
        "assignment_reason": assignment_reason,
        "followup_draft": followup_draft,
        "logs": logs,
    }
