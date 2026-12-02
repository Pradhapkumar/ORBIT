import datetime
import pytest
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.models.hospital import Hospital
from backend.app.models.clinical import Encounter, DiagnosticReport

def test_medical_timeline_retrieval(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    pat = db.query(Patient).filter(Patient.patient_id == "PAT-2026-000001").first()
    hosp = db.query(Hospital).first()

    # Seed an encounter and report
    enc = Encounter(
        patient_id=pat.id,
        hospital_id=hosp.id,
        doctor_id=doc.id,
        encounter_type="OUTPATIENT",
        start_date=datetime.datetime(2024, 3, 14, 10, 0, tzinfo=datetime.timezone.utc),
        reason="Lower back evaluation"
    )
    db.add(enc)
    db.commit()
    db.refresh(enc)

    rep = DiagnosticReport(
        encounter_id=enc.id,
        patient_id=pat.id,
        title="CT Abdomen",
        category="CT",
        findings="Both kidneys present and normal.",
        report_date=datetime.datetime(2024, 3, 14, 11, 0, tzinfo=datetime.timezone.utc)
    )
    db.add(rep)
    db.commit()

    headers = auth_headers(doc)
    res = client.get(f"/api/v1/patients/{pat.patient_id}/timeline", headers=headers)
    assert res.status_code == 200
    timeline = res.json()
    assert len(timeline) >= 2
    types = [e["type"] for e in timeline]
    assert "VISIT" in types
    assert "IMAGING" in types

def test_create_medical_event(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    pat = db.query(Patient).filter(Patient.patient_id == "PAT-2026-000001").first()
    hosp = db.query(Hospital).first()

    headers = auth_headers(doc)
    payload = {
        "patient_id": str(pat.id),
        "hospital_id": str(hosp.id),
        "event_type": "PROCEDURE",
        "event_date": "2025-05-10T10:00:00Z",
        "title": "Renal Biopsy",
        "description": "Ultrasound guided needle biopsy of right kidney",
        "source": "HOSPITAL_EMR"
    }

    res = client.post("/api/v1/medical-events", json=payload, headers=headers)
    assert res.status_code == 201
    assert res.json()["title"] == "Renal Biopsy"
