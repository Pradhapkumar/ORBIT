import pytest
from backend.app.models.user import User
from backend.app.models.patient import Patient

def test_search_patients_as_doctor(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    headers = auth_headers(doc)

    res = client.get("/api/v1/patients?q=Sarah", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["patient_id"] == "PAT-2026-000001"
    assert data[0]["first_name"] == "Sarah"

def test_search_patients_by_id(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    headers = auth_headers(doc)

    res = client.get("/api/v1/patients?q=PAT-2026-000002", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["last_name"] == "Vance"

def test_get_patient_profile(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    headers = auth_headers(doc)

    res = client.get("/api/v1/patients/PAT-2026-000001", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["patient_id"] == "PAT-2026-000001"
    assert data["blood_group"] == "O+"
    assert "Penicillin" in data["allergies"]

def test_patient_self_access_only(client, db, auth_headers):
    pat1_user = db.query(User).filter(User.username == "pat1_test").first()
    headers = auth_headers(pat1_user)

    # Allowed: Accessing own record
    res_own = client.get("/api/v1/patients/PAT-2026-000001", headers=headers)
    assert res_own.status_code == 200

    # Forbidden: Accessing another patient's record
    res_other = client.get("/api/v1/patients/PAT-2026-000002", headers=headers)
    assert res_other.status_code == 403
