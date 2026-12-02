import pytest
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.models.hospital import Hospital

def test_create_and_revoke_consent(client, db, auth_headers):
    pat_user = db.query(User).filter(User.username == "pat1_test").first()
    pat = db.query(Patient).filter(Patient.patient_id == "PAT-2026-000001").first()
    hosp = db.query(Hospital).filter(Hospital.code == "HOSP-002").first()

    headers = auth_headers(pat_user)

    # 1. Create Consent
    create_res = client.post("/api/v1/consents", json={
        "patient_id": str(pat.id),
        "requesting_hospital_id": str(hosp.id),
        "requested_scope": "FULL_AUTHORIZED_HISTORY",
        "purpose": "Consultation at St Jude Clinical Center",
        "expires_in_days": 30
    }, headers=headers)
    assert create_res.status_code == 201
    consent_id = create_res.json()["id"]
    assert create_res.json()["status"] == "GRANTED"

    # 2. List Consents
    list_res = client.get("/api/v1/consents", headers=headers)
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1

    # 3. Revoke Consent
    revoke_res = client.post(f"/api/v1/consents/{consent_id}/revoke", json={
        "reason": "Completed second opinion"
    }, headers=headers)
    assert revoke_res.status_code == 200
    assert revoke_res.json()["status"] == "REVOKED"
