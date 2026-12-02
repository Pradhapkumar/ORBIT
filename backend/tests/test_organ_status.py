import datetime
import pytest
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.models.hospital import Hospital
from backend.app.models.organ import OrganStatus

def test_organ_status_cards_and_history(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    pat = db.query(Patient).filter(Patient.patient_id == "PAT-2026-000001").first()
    hosp = db.query(Hospital).first()

    # Add historical organ statuses
    org1 = OrganStatus(
        patient_id=pat.id,
        hospital_id=hosp.id,
        organ="RIGHT_KIDNEY",
        status="PRESENT",
        event_date=datetime.datetime(2024, 1, 1, tzinfo=datetime.timezone.utc),
        confidence=1.0,
        notes="Normal scan"
    )
    org2 = OrganStatus(
        patient_id=pat.id,
        hospital_id=hosp.id,
        organ="RIGHT_KIDNEY",
        status="PRESENT",
        event_date=datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc),
        confidence=0.99,
        notes="Follow-up ultrasound"
    )
    db.add_all([org1, org2])
    db.commit()

    headers = auth_headers(doc)
    res = client.get(f"/api/v1/patients/{pat.patient_id}/organ-status", headers=headers)
    assert res.status_code == 200
    cards = res.json()
    assert len(cards) == 7 # All 7 major tracked organs
    
    rk = next(c for c in cards if c["organ"] == "RIGHT_KIDNEY")
    assert rk["current_status"] == "PRESENT"
    assert len(rk["history"]) == 2

def test_record_organ_status_endpoint(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    pat = db.query(Patient).filter(Patient.patient_id == "PAT-2026-000001").first()
    hosp = db.query(Hospital).first()

    headers = auth_headers(doc)
    payload = {
        "patient_id": str(pat.id),
        "hospital_id": str(hosp.id),
        "organ": "LIVER",
        "status": "PRESENT",
        "event_date": "2026-01-15T08:00:00Z",
        "confidence": 0.95,
        "notes": "Verified via MRI"
    }

    res = client.post("/api/v1/organ-status", json=payload, headers=headers)
    assert res.status_code == 201
    assert res.json()["organ"] == "LIVER"
    assert res.json()["status"] == "PRESENT"
