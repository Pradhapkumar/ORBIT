import pytest
from backend.app.models.user import User

def test_regulator_dashboard_access(client, db, auth_headers):
    reg = db.query(User).filter(User.username == "reg_test").first()
    headers = auth_headers(reg)

    res = client.get("/api/v1/regulatory/dashboard", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert "total_patients" in data
    assert "total_hospitals" in data

def test_patient_blocked_from_regulatory_dashboard(client, db, auth_headers):
    pat_user = db.query(User).filter(User.username == "pat1_test").first()
    headers = auth_headers(pat_user)

    res = client.get("/api/v1/regulatory/dashboard", headers=headers)
    assert res.status_code == 403

def test_doctor_blocked_from_regulatory_dashboard(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    headers = auth_headers(doc)

    res = client.get("/api/v1/regulatory/dashboard", headers=headers)
    assert res.status_code == 403

def test_health_and_readiness_endpoints(client):
    res_health = client.get("/health")
    assert res_health.status_code == 200
    assert res_health.json()["status"] == "healthy"

    res_ready = client.get("/ready")
    assert res_ready.status_code == 200
    assert res_ready.json()["status"] == "ready"
