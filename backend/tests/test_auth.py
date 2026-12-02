import pytest
from backend.app.models.user import User

def test_login_success(client, db):
    res = client.post("/api/v1/auth/login", json={
        "username_or_email": "doc_test",
        "password": "Password123!"
    })
    assert res.status_code == 200
    data = res.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["role"] == "DOCTOR"
    assert data["username"] == "doc_test"

def test_login_failure_wrong_password(client):
    res = client.post("/api/v1/auth/login", json={
        "username_or_email": "doc_test",
        "password": "WrongPassword!"
    })
    assert res.status_code == 401

def test_login_failure_unknown_user(client):
    res = client.post("/api/v1/auth/login", json={
        "username_or_email": "unknown_user",
        "password": "Password123!"
    })
    assert res.status_code == 401

def test_refresh_token(client, db):
    login_res = client.post("/api/v1/auth/login", json={
        "username_or_email": "doc_test",
        "password": "Password123!"
    })
    refresh_token = login_res.json()["refresh_token"]

    ref_res = client.post("/api/v1/auth/refresh", json={
        "refresh_token": refresh_token
    })
    assert ref_res.status_code == 200
    assert "access_token" in ref_res.json()

def test_get_me(client, db, auth_headers):
    doc = db.query(User).filter(User.username == "doc_test").first()
    headers = auth_headers(doc)

    res = client.get("/api/v1/auth/me", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["username"] == "doc_test"
    assert data["role_name"] == "DOCTOR"
    assert "patient:search" in data["permissions"]
