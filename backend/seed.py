import datetime
import uuid
import sys
import os

# Ensure project root is in python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from sqlalchemy.orm import Session
from backend.app.db.session import engine, SessionLocal
from backend.app.db.base import Base
from backend.app.core.config import settings
from backend.app.core.security import hash_password
from backend.app.models import (
    Role, User, Hospital, Patient, PatientIdentifier,
    Encounter, Diagnosis, Medication, Allergy, Observation,
    DiagnosticReport, Procedure, MedicalEvent, OrganStatus,
    Consent, ConsentEvent, AuditLog, EvidenceRecord, AnomalyCase
)
from backend.app.core.logging import logger

def seed_database():
    logger.info("Dropping and recreating tables for idempotent seed...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        logger.info("1. Seeding Roles...")
        roles_data = [
            ("PATIENT", "Standard patient access to own records and consents"),
            ("DOCTOR", "Clinical medical staff with search and encounter entry permissions"),
            ("HOSPITAL_ADMIN", "Hospital administrator managing staff and local records"),
            ("REGULATOR", "Health regulatory officer monitoring compliance and anomalies"),
            ("SYSTEM_ADMIN", "Technical system administrator")
        ]
        role_map = {}
        for name, desc in roles_data:
            role = Role(name=name, description=desc)
            db.add(role)
            db.commit()
            db.refresh(role)
            role_map[name] = role

        logger.info("2. Seeding 5 Synthetic Hospitals...")
        hospitals_data = [
            ("HOSP-001", "Metro Health General Hospital", "New York, NY", "450 10th Ave, New York, NY 10018", "metro.health@orbit.demo", "+1-212-555-0100", "ACADEMIC_MEDICAL_CENTER"),
            ("HOSP-002", "St. Jude Clinical Center", "Boston, MA", "25 Longwood Ave, Boston, MA 02115", "stjude.clinical@orbit.demo", "+1-617-555-0150", "REGIONAL_HOSPITAL"),
            ("HOSP-003", "Pacific Surgical Care Center", "San Francisco, CA", "888 Howard St, San Francisco, CA 94103", "pacific.surgical@orbit.demo", "+1-415-555-0200", "SURGICAL_SPECIALTY"),
            ("HOSP-004", "Apex Diagnostics Laboratory", "Chicago, IL", "1200 N Michigan Ave, Chicago, IL 60611", "apex.lab@orbit.demo", "+1-312-555-0300", "DIAGNOSTIC_CENTER"),
            ("HOSP-005", "Trinity Organ Research Institute", "Houston, TX", "6400 Fannin St, Houston, TX 77030", "trinity.research@orbit.demo", "+1-713-555-0400", "TRANSPLANT_SPECIALTY")
        ]
        hosp_map = {}
        for code, name, loc, addr, email, phone, ftype in hospitals_data:
            hosp = Hospital(
                code=code,
                name=name,
                location=loc,
                address=addr,
                contact_email=email,
                phone=phone,
                facility_type=ftype
            )
            db.add(hosp)
            db.commit()
            db.refresh(hosp)
            hosp_map[code] = hosp

        logger.info("3. Seeding Demo Accounts...")
        default_hashed_pwd = hash_password(settings.DEMO_PASSWORD)

        demo_users_data = [
            ("doctor@orbit.demo", "doctor", "Dr. Christopher House", "DOCTOR", hosp_map["HOSP-001"].id, "+1-555-0101"),
            ("admin@orbit.demo", "admin", "Admin Richard Sterling", "HOSPITAL_ADMIN", hosp_map["HOSP-001"].id, "+1-555-0102"),
            ("regulator@orbit.demo", "regulator", "Officer Jane Vance", "REGULATOR", None, "+1-555-0103"),
            ("patient@orbit.demo", "patient", "Sarah Jenkins", "PATIENT", None, "+1-555-0104")
        ]
        user_map = {}
        for email, uname, fname, rname, hid, ph in demo_users_data:
            u = User(
                email=email,
                username=uname,
                full_name=fname,
                role_name=rname,
                password_hash=default_hashed_pwd,
                hospital_id=hid,
                phone=ph,
                is_active=True,
                is_verified=True
            )
            db.add(u)
            db.commit()
            db.refresh(u)
            user_map[uname] = u

        logger.info("4. Seeding 20 Synthetic Patients...")
        patient_profiles = [
            # 3 Core Scenarios
            ("PAT-2026-000001", "Sarah", "Jenkins", "1988-04-12", "FEMALE", "O+", "+1-555-1001", "sarah.jenkins@mock.org", ["Penicillin"], ["Low Back Pain", "Seasonal Allergies"], "NORMAL", "PAT-1001"),
            ("PAT-2026-000002", "Michael", "Vance", "1975-09-22", "MALE", "A-", "+1-555-1002", "michael.vance@mock.org", ["Sulfa drugs"], ["Renal Cell Carcinoma", "Hypertension"], "NORMAL", "PAT-1002"),
            ("PAT-2026-000003", "David", "Miller", "1992-11-05", "MALE", "B+", "+1-555-1003", "david.miller@mock.org", [], ["Mild Asthma", "Acute Flank Pain"], "HIGH_RISK", "PAT-1003"),
            # 17 Diverse Synthetic Patients
            ("PAT-2026-000004", "Emma", "Watson", "1990-04-15", "FEMALE", "AB+", "+1-555-1004", "emma.w@mock.org", ["Latex"], ["Migraine"], "NORMAL", None),
            ("PAT-2026-000005", "James", "Carter", "1964-06-30", "MALE", "O-", "+1-555-1005", "james.c@mock.org", ["Aspirin"], ["Type 2 Diabetes", "Coronary Artery Disease"], "NORMAL", None),
            ("PAT-2026-000006", "Sophia", "Martinez", "1985-02-18", "FEMALE", "A+", "+1-555-1006", "sophia.m@mock.org", [], ["Hypothyroidism"], "NORMAL", None),
            ("PAT-2026-000007", "Robert", "Downey", "1970-04-04", "MALE", "B-", "+1-555-1007", "robert.d@mock.org", ["Iodine Contrast"], ["Hyperlipidemia"], "NORMAL", None),
            ("PAT-2026-000008", "Emily", "Dickinson", "1999-12-10", "FEMALE", "AB-", "+1-555-1008", "emily.d@mock.org", [], ["Iron Deficiency Anemia"], "NORMAL", None),
            ("PAT-2026-000009", "William", "Shakespeare", "1955-04-26", "MALE", "O+", "+1-555-1009", "will.s@mock.org", ["Codeine"], ["Osteoarthritis", "Chronic Kidney Disease Stage 2"], "REVIEW_REQUIRED", None),
            ("PAT-2026-000010", "Ada", "Lovelace", "1995-12-10", "FEMALE", "A-", "+1-555-1010", "ada.l@mock.org", [], ["Gastritis"], "NORMAL", None),
            ("PAT-2026-000011", "Alexander", "Fleming", "1962-08-06", "MALE", "O+", "+1-555-1011", "alex.f@mock.org", [], ["Essential Hypertension"], "NORMAL", None),
            ("PAT-2026-000012", "Marie", "Curie", "1982-11-07", "FEMALE", "B+", "+1-555-1012", "marie.c@mock.org", ["NSAIDs"], ["Radiation Dermatitis History"], "NORMAL", None),
            ("PAT-2026-000013", "Isaac", "Newton", "1978-01-04", "MALE", "A+", "+1-555-1013", "isaac.n@mock.org", [], ["Insomnia", "Gout"], "NORMAL", None),
            ("PAT-2026-000014", "Florence", "Nightingale", "1989-05-12", "FEMALE", "AB+", "+1-555-1014", "florence.n@mock.org", ["Penicillin"], ["Chronic Fatigue Syndrome"], "NORMAL", None),
            ("PAT-2026-000015", "Louis", "Pasteur", "1958-12-27", "MALE", "O-", "+1-555-1015", "louis.p@mock.org", [], ["Atrial Fibrillation"], "NORMAL", None),
            ("PAT-2026-000016", "Rosalind", "Franklin", "1993-07-25", "FEMALE", "A-", "+1-555-1016", "rosalind.f@mock.org", [], ["Ovarian Cyst History"], "NORMAL", None),
            ("PAT-2026-000017", "Charles", "Darwin", "1966-02-12", "MALE", "B-", "+1-555-1017", "charles.d@mock.org", ["Shellfish"], ["Irritable Bowel Syndrome"], "NORMAL", None),
            ("PAT-2026-000018", "Gregor", "Mendel", "1972-07-20", "MALE", "O+", "+1-555-1018", "gregor.m@mock.org", [], ["Kidney Stones History", "Nephrolithiasis"], "REVIEW_REQUIRED", None),
            ("PAT-2026-000019", "Clara", "Barton", "1987-12-25", "FEMALE", "AB-", "+1-555-1019", "clara.b@mock.org", ["Sulfa"], ["Mild Scoliosis"], "NORMAL", None),
            ("PAT-2026-000020", "Edward", "Jenner", "1960-05-17", "MALE", "A+", "+1-555-1020", "edward.j@mock.org", [], ["Benign Prostatic Hyperplasia"], "NORMAL", None)
        ]

        patient_map = {}
        for pid, fname, lname, dob, gender, blood, ph, email, allergies, conds, rstatus, alias in patient_profiles:
            # Link patient@orbit.demo to PAT-2026-000001 (Sarah Jenkins)
            linked_user_id = user_map["patient"].id if pid == "PAT-2026-000001" else None

            p = Patient(
                patient_id=pid,
                user_id=linked_user_id,
                first_name=fname,
                last_name=lname,
                date_of_birth=dob,
                gender=gender,
                blood_group=blood,
                phone=ph,
                email=email,
                address="742 Evergreen Terrace, Springfield",
                emergency_contact={"name": f"Contact for {fname}", "relation": "Family", "phone": "+1-555-0999"},
                allergies=allergies,
                key_conditions=conds,
                risk_status=rstatus,
                current_hospital_id=hosp_map["HOSP-001"].id
            )
            db.add(p)
            db.commit()
            db.refresh(p)
            patient_map[pid] = p

            # Add primary MRN and alias identifier if available
            db.add(PatientIdentifier(patient_id_ref=p.id, identifier_type="MRN", identifier_value=f"MRN-{pid[-6:]}", issuer="ORBIT_CHAIN"))
            if alias:
                db.add(PatientIdentifier(patient_id_ref=p.id, identifier_type="HACKATHON_ALIAS", identifier_value=alias, issuer="DEMO_ROSTER"))
            db.commit()

        logger.info("5. Building Clinical Histories & Key Scenarios...")

        # ----------------------------------------------------
        # SCENARIO 1: PAT-2026-000001 / PAT-1001 (Sarah Jenkins) - NORMAL HISTORY
        # ----------------------------------------------------
        p1 = patient_map["PAT-2026-000001"]
        # Visit 1: 2024 CT Scan at Hospital A (HOSP-001)
        enc1_p1 = Encounter(patient_id=p1.id, hospital_id=hosp_map["HOSP-001"].id, doctor_id=user_map["doctor"].id, encounter_type="OUTPATIENT", start_date=datetime.datetime(2024, 3, 14, 10, 0, tzinfo=datetime.timezone.utc), reason="Chronic lower back pain evaluation")
        db.add(enc1_p1)
        db.commit()
        db.refresh(enc1_p1)

        rep1_p1 = DiagnosticReport(encounter_id=enc1_p1.id, patient_id=p1.id, title="Abdominal & Pelvic CT with IV Contrast", category="CT", findings="Bilateral renal parenchyma intact. Both right and left kidneys are PRESENT, normal in size, position, and enhancement. No calculi or hydronephrosis.", conclusion="Normal bilateral kidneys present in renal fossae.", report_date=datetime.datetime(2024, 3, 14, 11, 30, tzinfo=datetime.timezone.utc))
        db.add(rep1_p1)
        db.commit()
        db.refresh(rep1_p1)

        db.add(Diagnosis(encounter_id=enc1_p1.id, patient_id=p1.id, code="M54.5", description="Low back pain, unspecified", status="ACTIVE", diagnosed_date=datetime.datetime(2024, 3, 14, tzinfo=datetime.timezone.utc)))
        db.add(Medication(encounter_id=enc1_p1.id, patient_id=p1.id, name="Ibuprofen", dosage="400mg", frequency="TID PRN", route="ORAL", status="COMPLETED", start_date=datetime.datetime(2024, 3, 14, tzinfo=datetime.timezone.utc), end_date=datetime.datetime(2024, 3, 28, tzinfo=datetime.timezone.utc)))
        
        # Organ states 2024
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-001"].id, organ="RIGHT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2024, 3, 14, tzinfo=datetime.timezone.utc), source_report_id=rep1_p1.id, confidence=0.98, notes="Verified intact via CT"))
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-001"].id, organ="LEFT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2024, 3, 14, tzinfo=datetime.timezone.utc), source_report_id=rep1_p1.id, confidence=0.98, notes="Verified intact via CT"))
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-001"].id, organ="LIVER", status="PRESENT", event_date=datetime.datetime(2024, 3, 14, tzinfo=datetime.timezone.utc), confidence=1.0))
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-001"].id, organ="HEART", status="PRESENT", event_date=datetime.datetime(2024, 3, 14, tzinfo=datetime.timezone.utc), confidence=1.0))
        db.commit()

        # Visit 2: 2025 Renal Ultrasound at Hospital B (HOSP-002)
        enc2_p1 = Encounter(patient_id=p1.id, hospital_id=hosp_map["HOSP-002"].id, doctor_id=user_map["doctor"].id, encounter_type="OUTPATIENT", start_date=datetime.datetime(2025, 6, 20, 14, 0, tzinfo=datetime.timezone.utc), reason="Annual health maintenance checkup")
        db.add(enc2_p1)
        db.commit()
        db.refresh(enc2_p1)

        rep2_p1 = DiagnosticReport(encounter_id=enc2_p1.id, patient_id=p1.id, title="Renal & Bladder Ultrasound", category="ULTRASOUND", findings="Right kidney length 10.4 cm, left kidney length 10.6 cm. Corticomedullary differentiation preserved bilaterally. Both kidneys PRESENT.", conclusion="Healthy bilateral renal anatomy.", report_date=datetime.datetime(2025, 6, 20, 15, 0, tzinfo=datetime.timezone.utc))
        db.add(rep2_p1)
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-002"].id, organ="RIGHT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2025, 6, 20, tzinfo=datetime.timezone.utc), source_report_id=rep2_p1.id, confidence=0.99))
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-002"].id, organ="LEFT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2025, 6, 20, tzinfo=datetime.timezone.utc), source_report_id=rep2_p1.id, confidence=0.99))
        db.commit()

        # Visit 3: 2026 Routine Lab Check at Hospital D (HOSP-004)
        enc3_p1 = Encounter(patient_id=p1.id, hospital_id=hosp_map["HOSP-004"].id, encounter_type="OUTPATIENT", start_date=datetime.datetime(2026, 2, 10, 9, 0, tzinfo=datetime.timezone.utc), reason="Routine metabolic lab panel")
        db.add(enc3_p1)
        db.commit()
        db.refresh(enc3_p1)
        db.add(Observation(encounter_id=enc3_p1.id, patient_id=p1.id, category="LAB", code="2160-0", description="Serum Creatinine", value_numeric=0.85, unit="mg/dL", observed_date=datetime.datetime(2026, 2, 10, tzinfo=datetime.timezone.utc)))
        db.add(Observation(encounter_id=enc3_p1.id, patient_id=p1.id, category="LAB", code="33914-3", description="Estimated GFR", value_numeric=95.0, unit="mL/min/1.73m2", observed_date=datetime.datetime(2026, 2, 10, tzinfo=datetime.timezone.utc)))
        db.add(OrganStatus(patient_id=p1.id, hospital_id=hosp_map["HOSP-004"].id, organ="RIGHT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2026, 2, 10, tzinfo=datetime.timezone.utc), confidence=1.0, notes="Stable baseline"))
        db.commit()

        # ----------------------------------------------------
        # SCENARIO 2: PAT-2026-000002 / PAT-1002 (Michael Vance) - LEGITIMATE NEPHRECTOMY
        # ----------------------------------------------------
        p2 = patient_map["PAT-2026-000002"]
        # Visit 1: 2024 Ultrasound at Hospital A (HOSP-001) - Right Kidney Present with renal mass
        enc1_p2 = Encounter(patient_id=p2.id, hospital_id=hosp_map["HOSP-001"].id, doctor_id=user_map["doctor"].id, encounter_type="OUTPATIENT", start_date=datetime.datetime(2024, 1, 10, 10, 0, tzinfo=datetime.timezone.utc), reason="Painless gross hematuria and flank fullness")
        db.add(enc1_p2)
        db.commit()
        db.refresh(enc1_p2)

        rep1_p2 = DiagnosticReport(encounter_id=enc1_p2.id, patient_id=p2.id, title="Abdominal & Renal Ultrasound", category="ULTRASOUND", findings="Right kidney measures 11.2 cm, demonstrates a 4.2 cm heterogenous vascular mass in the upper pole. Left kidney is PRESENT and normal.", conclusion="Suspicious solid renal mass, right kidney. Malignancy suspected.", report_date=datetime.datetime(2024, 1, 10, tzinfo=datetime.timezone.utc))
        db.add(rep1_p2)
        db.add(Diagnosis(encounter_id=enc1_p2.id, patient_id=p2.id, code="C64.1", description="Malignant neoplasm of right kidney", status="ACTIVE", diagnosed_date=datetime.datetime(2024, 1, 10, tzinfo=datetime.timezone.utc)))
        db.add(OrganStatus(patient_id=p2.id, hospital_id=hosp_map["HOSP-001"].id, organ="RIGHT_KIDNEY", status="ABNORMAL", event_date=datetime.datetime(2024, 1, 10, tzinfo=datetime.timezone.utc), source_report_id=rep1_p2.id, notes="Renal mass 4.2 cm upper pole"))
        db.add(OrganStatus(patient_id=p2.id, hospital_id=hosp_map["HOSP-001"].id, organ="LEFT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2024, 1, 10, tzinfo=datetime.timezone.utc), source_report_id=rep1_p2.id))
        db.commit()

        # Visit 2: 2025 Scheduled Radical Nephrectomy at Hospital C (HOSP-003)
        enc2_p2 = Encounter(patient_id=p2.id, hospital_id=hosp_map["HOSP-003"].id, doctor_id=user_map["doctor"].id, encounter_type="SURGERY", start_date=datetime.datetime(2025, 4, 15, 7, 30, tzinfo=datetime.timezone.utc), end_date=datetime.datetime(2025, 4, 18, 12, 0, tzinfo=datetime.timezone.utc), reason="Scheduled Laparoscopic Radical Right Nephrectomy")
        db.add(enc2_p2)
        db.commit()
        db.refresh(enc2_p2)

        # Consent record for nephrectomy
        consent_p2 = Consent(
            patient_id=p2.id,
            requesting_hospital_id=hosp_map["HOSP-003"].id,
            granted_to_user_id=user_map["doctor"].id,
            requested_scope="FULL_AUTHORIZED_HISTORY",
            purpose="Surgical Radical Right Nephrectomy Authorization (CPT 50220)",
            status="GRANTED",
            granted_at=datetime.datetime(2025, 4, 14, 16, 0, tzinfo=datetime.timezone.utc),
            expires_at=datetime.datetime(2025, 5, 14, 16, 0, tzinfo=datetime.timezone.utc)
        )
        db.add(consent_p2)
        db.commit()
        db.refresh(consent_p2)

        # Documented Procedure
        proc_p2 = Procedure(
            encounter_id=enc2_p2.id,
            patient_id=p2.id,
            code="50220",
            description="Nephrectomy, including partial ureterectomy; radical (Right)",
            category="SURGICAL",
            status="COMPLETED",
            procedure_date=datetime.datetime(2025, 4, 15, 9, 0, tzinfo=datetime.timezone.utc),
            notes="Successful radical right nephrectomy with clear margins. Specimen sent to surgical pathology."
        )
        db.add(proc_p2)
        db.commit()
        db.refresh(proc_p2)

        # Post-operative Report
        rep2_p2 = DiagnosticReport(
            encounter_id=enc2_p2.id,
            patient_id=p2.id,
            title="Post-Operative Contrast Abdominal CT",
            category="CT",
            findings="Status post-resection of right kidney. Right renal fossa is clean with surgical clips in place. Left kidney is PRESENT with compensatory hypertrophy.",
            conclusion="Expected post-radical nephrectomy appearance. Right kidney surgically ABSENT.",
            report_date=datetime.datetime(2025, 4, 17, tzinfo=datetime.timezone.utc)
        )
        db.add(rep2_p2)
        db.commit()
        db.refresh(rep2_p2)

        # Organ Status: ABSENT (Verified by procedure)
        db.add(OrganStatus(
            patient_id=p2.id,
            hospital_id=hosp_map["HOSP-003"].id,
            organ="RIGHT_KIDNEY",
            status="ABSENT",
            event_date=datetime.datetime(2025, 4, 17, tzinfo=datetime.timezone.utc),
            verified_procedure_id=proc_p2.id,
            source_report_id=rep2_p2.id,
            confidence=1.0,
            notes="Documented surgical excision (CPT 50220)"
        ))
        db.commit()

        # ----------------------------------------------------
        # SCENARIO 3: PAT-2026-000003 / PAT-1003 (David Miller) - UNEXPLAINED ANOMALY
        # ----------------------------------------------------
        p3 = patient_map["PAT-2026-000003"]
        # Visit 1: 2024 Abdominal CT at Hospital A (HOSP-001) - Right Kidney Present
        enc1_p3 = Encounter(patient_id=p3.id, hospital_id=hosp_map["HOSP-001"].id, doctor_id=user_map["doctor"].id, encounter_type="OUTPATIENT", start_date=datetime.datetime(2024, 5, 10, 11, 0, tzinfo=datetime.timezone.utc), reason="Pre-employment comprehensive executive physical")
        db.add(enc1_p3)
        db.commit()
        db.refresh(enc1_p3)

        rep1_p3 = DiagnosticReport(encounter_id=enc1_p3.id, patient_id=p3.id, title="Abdominal & Pelvic CT Scan", category="CT", findings="Bilateral renal structures normal. Right and left kidneys are PRESENT, intact, and well-perfused.", conclusion="Unremarkable abdominal anatomy.", report_date=datetime.datetime(2024, 5, 10, tzinfo=datetime.timezone.utc))
        db.add(rep1_p3)
        db.add(OrganStatus(patient_id=p3.id, hospital_id=hosp_map["HOSP-001"].id, organ="RIGHT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2024, 5, 10, tzinfo=datetime.timezone.utc), source_report_id=rep1_p3.id, confidence=0.99))
        db.add(OrganStatus(patient_id=p3.id, hospital_id=hosp_map["HOSP-001"].id, organ="LEFT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2024, 5, 10, tzinfo=datetime.timezone.utc), source_report_id=rep1_p3.id, confidence=0.99))
        db.commit()

        # Visit 2: 2025 Ultrasound at Hospital B (HOSP-002) - Right Kidney Present
        enc2_p3 = Encounter(patient_id=p3.id, hospital_id=hosp_map["HOSP-002"].id, encounter_type="OUTPATIENT", start_date=datetime.datetime(2025, 7, 18, 15, 30, tzinfo=datetime.timezone.utc), reason="Follow-up abdominal sonogram")
        db.add(enc2_p3)
        db.commit()
        db.refresh(enc2_p3)

        rep2_p3 = DiagnosticReport(encounter_id=enc2_p3.id, patient_id=p3.id, title="Abdominal Ultrasound", category="ULTRASOUND", findings="Right kidney 10.7 cm, left kidney 10.5 cm. Normal bilateral corticomedullary ratio. Both kidneys PRESENT.", conclusion="Normal scan.", report_date=datetime.datetime(2025, 7, 18, tzinfo=datetime.timezone.utc))
        db.add(rep2_p3)
        db.add(OrganStatus(patient_id=p3.id, hospital_id=hosp_map["HOSP-002"].id, organ="RIGHT_KIDNEY", status="PRESENT", event_date=datetime.datetime(2025, 7, 18, tzinfo=datetime.timezone.utc), source_report_id=rep2_p3.id, confidence=0.98))
        db.commit()

        # Visit 3: 2026 CT at Hospital C (HOSP-003) - RIGHT KIDNEY ABSENT (Unexplained, no procedure on file!)
        enc3_p3 = Encounter(patient_id=p3.id, hospital_id=hosp_map["HOSP-003"].id, doctor_id=user_map["doctor"].id, encounter_type="EMERGENCY", start_date=datetime.datetime(2026, 8, 22, 21, 15, tzinfo=datetime.timezone.utc), reason="Acute severe flank pain and hypotension")
        db.add(enc3_p3)
        db.commit()
        db.refresh(enc3_p3)

        rep3_p3 = DiagnosticReport(encounter_id=enc3_p3.id, patient_id=p3.id, title="Emergency Contrast Abdominal CT", category="CT", findings="The left kidney is present and functioning. The right kidney is completely ABSENT. The right renal fossa is empty with deep surgical-grade vascular ligation scars. No matching procedural record or nephrectomy consent found on patient historical network ledger.", conclusion="Unexplained surgical absence of the right kidney.", report_date=datetime.datetime(2026, 8, 22, tzinfo=datetime.timezone.utc))
        db.add(rep3_p3)
        db.commit()
        db.refresh(rep3_p3)

        org_absent_p3 = OrganStatus(
            patient_id=p3.id,
            hospital_id=hosp_map["HOSP-003"].id,
            organ="RIGHT_KIDNEY",
            status="ABSENT",
            event_date=datetime.datetime(2026, 8, 22, tzinfo=datetime.timezone.utc),
            source_report_id=rep3_p3.id,
            confidence=0.99,
            notes="UNEXPLAINED ABSENCE: No matching CPT code or consent on cross-hospital records."
        )
        db.add(org_absent_p3)
        db.commit()

        # Seed Anomaly Case on Regulatory Dashboard
        anomaly_case_p3 = AnomalyCase(
            patient_id=p3.id,
            organ="RIGHT_KIDNEY",
            current_status="ABSENT",
            previous_status="PRESENT",
            risk_score=94,
            risk_category="HIGH_RISK",
            reasons=[
                "Organ status transitioned from PRESENT (2024, 2025) to ABSENT (2026).",
                "No matching surgical CPT nephrectomy procedure documented across 5 connected hospitals.",
                "No post-operative clinical documentation or medical justification found.",
                "Missing surgical consent authorization record on medical ledger."
            ],
            status="PENDING_REVIEW",
            assigned_to_user_id=user_map["regulator"].id
        )
        db.add(anomaly_case_p3)
        db.commit()
        db.refresh(anomaly_case_p3)

        # Seed Evidence Records for Anomaly Case
        db.add(EvidenceRecord(case_id=anomaly_case_p3.id, evidence_type="PROCEDURE", description="No matching CPT surgical procedure found on surgical ledger across network nodes", is_supporting=False, source_node="HOSP-003"))
        db.add(EvidenceRecord(case_id=anomaly_case_p3.id, evidence_type="REPORT", description="Diagnostic Report REP-2026: Confirmed surgical absence in right renal fossa", reference_id=f"REP-{str(rep3_p3.id)[:8]}", is_supporting=True, source_node="HOSP-003"))
        db.add(EvidenceRecord(case_id=anomaly_case_p3.id, evidence_type="CONSENT", description="No surgical excision consent authorization logged by patient", is_supporting=False, source_node="ORBIT_LEDGER"))
        db.commit()

        # ----------------------------------------------------
        # SEED CLINICAL TIMELINES FOR PATIENTS 4 THROUGH 20
        # ----------------------------------------------------
        for idx in range(4, 21):
            pid_str = f"PAT-2026-{idx:06d}"
            pat = patient_map[pid_str]

            # Encounter 1
            hosp_choice = hosp_map[f"HOSP-00{(idx % 5) + 1}"]
            enc = Encounter(
                patient_id=pat.id,
                hospital_id=hosp_choice.id,
                doctor_id=user_map["doctor"].id,
                encounter_type="OUTPATIENT",
                start_date=datetime.datetime(2023, (idx % 12) + 1, 10, tzinfo=datetime.timezone.utc),
                reason="Routine clinical intake and health survey"
            )
            db.add(enc)
            db.commit()
            db.refresh(enc)

            # Diagnostic Report
            rep = DiagnosticReport(
                encounter_id=enc.id,
                patient_id=pat.id,
                title="Chest & Abdomen Screening",
                category="XRAY" if idx % 2 == 0 else "ULTRASOUND",
                findings="Normal anatomical baseline. Cardiopulmonary and abdominal organs present and intact.",
                conclusion="No acute abnormalities.",
                report_date=enc.start_date
            )
            db.add(rep)

            # Observation
            db.add(Observation(
                encounter_id=enc.id,
                patient_id=pat.id,
                category="VITAL",
                code="8867-4",
                description="Heart Rate",
                value_numeric=72.0 + (idx % 10),
                unit="bpm",
                observed_date=enc.start_date
            ))

            # Organ Statuses (Normal Present)
            for organ_name in ["RIGHT_KIDNEY", "LEFT_KIDNEY", "LIVER", "HEART", "RIGHT_LUNG", "LEFT_LUNG"]:
                db.add(OrganStatus(
                    patient_id=pat.id,
                    hospital_id=hosp_choice.id,
                    organ=organ_name,
                    status="PRESENT",
                    event_date=enc.start_date,
                    source_report_id=rep.id,
                    confidence=1.0
                ))

            # Active Consent
            db.add(Consent(
                patient_id=pat.id,
                requesting_hospital_id=hosp_map["HOSP-001"].id,
                requested_scope="FULL_AUTHORIZED_HISTORY",
                purpose="Primary Care & Specialist Coordination",
                status="GRANTED",
                granted_at=datetime.datetime(2025, 1, 1, tzinfo=datetime.timezone.utc),
                expires_at=datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc)
            ))
            db.commit()

        # 6. Seed Sample Audit Trail Logs
        audit_samples = [
            AuditLog(actor_user_id=user_map["doctor"].id, patient_id=p1.id, hospital_id=hosp_map["HOSP-001"].id, action="PATIENT_VIEWED", entity_type="Patient", entity_id=str(p1.id), reason="Consultation review for chronic flank discomfort", ip_address="192.168.1.100"),
            AuditLog(actor_user_id=user_map["doctor"].id, patient_id=p2.id, hospital_id=hosp_map["HOSP-003"].id, action="MEDICAL_RECORD_CREATED", entity_type="Procedure", entity_id=str(proc_p2.id), reason="Documented surgical nephrectomy CPT 50220", ip_address="192.168.1.105"),
            AuditLog(actor_user_id=user_map["regulator"].id, patient_id=p3.id, hospital_id=hosp_map["HOSP-003"].id, action="RECORD_ACCESSED", entity_type="AnomalyCase", entity_id=str(anomaly_case_p3.id), reason="Regulatory investigation of unexplained right kidney status change", ip_address="10.0.0.50"),
            AuditLog(actor_user_id=user_map["admin"].id, patient_id=None, hospital_id=hosp_map["HOSP-001"].id, action="SEARCH_PATIENTS", entity_type="PatientList", reason="Quarterly hospital patient volume audit", ip_address="192.168.1.200")
        ]
        db.add_all(audit_samples)
        db.commit()

        logger.info("Database seeding completed successfully. 5 hospitals, 20 patients, and 3 core test scenarios seeded.")

    except Exception as e:
        logger.error(f"Seeding failed: {e}")
        db.rollback()
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
