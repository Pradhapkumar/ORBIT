import pytest
from backend.app.ai.copilot.grounded_qa import GroundedClinicalCopilot

def test_grounded_copilot_answers_with_citations():
    patient_data = {
        "patient_id": "PAT-1003",
        "first_name": "David",
        "last_name": "Miller",
        "risk_status": "HIGH_RISK",
        "allergies": []
    }
    organ_records = [
        {"id": "org-1", "organ": "RIGHT_KIDNEY", "status": "PRESENT", "event_date": "2024-05-10", "hospital_code": "HOSP-001"},
        {"id": "org-2", "organ": "RIGHT_KIDNEY", "status": "ABSENT", "event_date": "2026-08-22", "hospital_code": "HOSP-003"}
    ]
    timeline = [
        {"id": "evt-1", "title": "2024 CT Scan", "hospital_name": "Metro Health", "date": "2024-05-10"},
        {"id": "evt-2", "title": "2026 Emergency CT", "hospital_name": "Pacific Surgical Care", "date": "2026-08-22"}
    ]
    analysis = {
        "organ": "RIGHT_KIDNEY",
        "previous_status": "PRESENT",
        "current_status": "ABSENT",
        "risk_score": 94,
        "risk_category": "HIGH_RISK",
        "reasons": ["Unexplained organ absence without surgical code."],
        "missing_evidence": ["Documented CPT procedure code"]
    }

    # Query 1: Why flagged?
    res1 = GroundedClinicalCopilot.answer_query("Why is this case high risk?", patient_data, organ_records, timeline, analysis)
    assert res1["is_grounded"] is True
    assert "High-Risk" in res1["answer"]
    assert len(res1["citations"]) >= 1

    # Query 2: Kidney history
    res2 = GroundedClinicalCopilot.answer_query("Show kidney history", patient_data, organ_records, timeline, analysis)
    assert "RIGHT_KIDNEY" in res2["answer"]
    assert len(res2["citations"]) >= 2
