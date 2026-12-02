import os
import sys
import pytest
from datetime import datetime, timezone
import uuid

# Set test environment
os.environ["ENV"] = "testing"
os.environ["JWT_SECRET_KEY"] = "test_access_secret_key_12345"
os.environ["JWT_REFRESH_SECRET_KEY"] = "test_refresh_secret_key_12345"

# Ensure root is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from backend.app.db.base import Base
from backend.app.db.session import get_db
from backend.app.main import app
from backend.app.core.security import hash_password, create_access_token
from backend.app.models import (
    Role, User, Hospital, Patient, PatientIdentifier,
    Encounter, DiagnosticReport, Procedure, OrganStatus,
    Consent, AnomalyCase
)

# Test SQLite In-Memory Database Engine
TEST_DATABASE_URL = "sqlite:///:memory:"
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="session")
def db_engine():
    Base.metadata.create_all(bind=test_engine)
    yield test_engine
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture(scope="function")
def db(db_engine):
    session = TestingSessionLocal()
    
    # Clear tables before each test function to guarantee isolation
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(table.delete())
    session.commit()

    # Seed base test fixtures
    hashed_pwd = hash_password("Password123!")

    # 1. Hospitals
    hosp1 = Hospital(code="HOSP-001", name="Metro Health General Hospital", location="New York, NY")
    hosp2 = Hospital(code="HOSP-002", name="Pacific Surgical Care", location="San Francisco, CA")
    session.add_all([hosp1, hosp2])
    session.commit()

    # 2. Users
    doc = User(email="doctor@test.demo", username="doc_test", full_name="Dr. Tester", role_name="DOCTOR", password_hash=hashed_pwd, hospital_id=hosp1.id)
    reg = User(email="regulator@test.demo", username="reg_test", full_name="Reg Tester", role_name="REGULATOR", password_hash=hashed_pwd)
    admin = User(email="admin@test.demo", username="admin_test", full_name="Admin Tester", role_name="HOSPITAL_ADMIN", password_hash=hashed_pwd, hospital_id=hosp1.id)
    pat_user1 = User(email="pat1@test.demo", username="pat1_test", full_name="Sarah Jenkins", role_name="PATIENT", password_hash=hashed_pwd)
    pat_user2 = User(email="pat2@test.demo", username="pat2_test", full_name="Other Patient", role_name="PATIENT", password_hash=hashed_pwd)
    session.add_all([doc, reg, admin, pat_user1, pat_user2])
    session.commit()

    # 3. Patients
    p1 = Patient(
        patient_id="PAT-2026-000001",
        user_id=pat_user1.id,
        first_name="Sarah",
        last_name="Jenkins",
        date_of_birth="1988-04-12",
        gender="FEMALE",
        blood_group="O+",
        allergies=["Penicillin"],
        key_conditions=["Low Back Pain"],
        risk_status="NORMAL",
        current_hospital_id=hosp1.id
    )
    p2 = Patient(
        patient_id="PAT-2026-000002",
        user_id=pat_user2.id,
        first_name="Michael",
        last_name="Vance",
        date_of_birth="1975-09-22",
        gender="MALE",
        blood_group="A-",
        allergies=[],
        key_conditions=["Renal Mass"],
        risk_status="NORMAL",
        current_hospital_id=hosp2.id
    )
    session.add_all([p1, p2])
    session.commit()

    db_fixtures = {
        "hosp1": hosp1,
        "hosp2": hosp2,
        "doc": doc,
        "reg": reg,
        "admin": admin,
        "pat_user1": pat_user1,
        "pat_user2": pat_user2,
        "p1": p1,
        "p2": p2,
        "session": session
    }

    yield session
    session.close()

@pytest.fixture(scope="function")
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def auth_headers(db):
    def _make_headers(user: User):
        token = create_access_token(
            subject=user.username,
            user_id=user.id,
            role=user.role_name,
            hospital_id=user.hospital_id
        )
        return {"Authorization": f"Bearer {token}"}
    return _make_headers
