# ORBIT — System Architecture & Technical Specifications

## Phase 1 Foundation Architecture

ORBIT (AI-Powered Patient Health & Organ Traceability System) is engineered as an institutional-grade, multi-hospital health continuity and organ anomaly compliance platform.

```
+----------------------------------------------------------------------------------------------------+
|                                           ORBIT PLATFORM                                            |
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|   +--------------------------------------------------------------------------------------------+   |
|   |                                  NEXT.JS 15 APP ROUTER UI                                  |   |
|   |                                                                                            |   |
|   |   +----------------+   +----------------+   +----------------+   +---------------------+   |   |
|   |   |  /dashboard    |   |  /patients     |   |  /consents     |   |  /regulatory        |   |   |
|   |   |  (Overview)    |   |  (Timeline/Org)|   |  (Privacy)     |   |  (Compliance/Alerts)|   |   |
|   |   +----------------+   +----------------+   +----------------+   +---------------------+   |   |
|   |                                                                                            |   |
|   |   [ TanStack Query Cache ] <---> [ React Hook Form + Zod ] <---> [ AuthContext / RBAC ]    |   |
|   +--------------------------------------------------------------------------------------------+   |
|                                                  |                                                 |
|                                       RESTful HTTPS / JWT Bearer                                   |
|                                                  v                                                 |
|   +--------------------------------------------------------------------------------------------+   |
|   |                                       FASTAPI BACKEND                                      |   |
|   |                                                                                            |   |
|   |   +---------------------+   +---------------------+   +--------------------------------+   |   |
|   |   | Middleware Pipeline |   | Security & RBAC     |   | Append-Only Audit Service      |   |   |
|   |   | • Request ID Gen    |   | • Argon2 Passwords  |   | • Immutable User & Entity Log  |   |   |
|   |   | • Security Headers  |   | • JWT Access/Ref    |   | • IP & Action Tracking         |   |   |
|   |   | • CORS Policies     |   | • 5-Role Matrix     |   | • Regulatory Traceability      |   |   |
|   |   +---------------------+   +---------------------+   +--------------------------------+   |   |
|   |                                                                                            |   |
|   |   +------------------------------------------------------------------------------------+   |   |
|   |   |                             API V1 ROUTING LAYER                                   |   |   |
|   |   |  /auth  •  /patients  •  /encounters  •  /medical-events  •  /organ-status         |   |   |
|   |   |  /hospitals  •  /consents  •  /audit  •  /regulatory  •  /health  •  /ready        |   |   |
|   |   +------------------------------------------------------------------------------------+   |   |
|   |                                                                                            |   |
|   |   +------------------------------------------------------------------------------------+   |   |
|   |   |                           BUSINESS SERVICES LAYER                                  |   |   |
|   |   | • AuthService • PatientService • TimelineService • OrganService • ConsentService   |   |   |
|   |   +------------------------------------------------------------------------------------+   |   |
|   |                                     |                               |                      |   |
|   |                                     v                               v                      |   |
|   |                   +----------------------------------+    +-----------------------+        |   |
|   |                   |     PHASE 2 AI & FHIR STUBS      |    |  SQLAlchemy 2 Models  |        |   |
|   |                   | • AIService Protocol             |    | • UUID Primary Keys   |        |   |
|   |                   | • MedicalNLPService (spaCy)      |    | • Timestamps & SoftDel|        |   |
|   |                   | • AnomalyDetectionService        |    | • Normalized Tables   |        |   |
|   |                   | • FHIR R4 JSON Mappers           |    +-----------------------+        |   |
|   |                   +----------------------------------+              |                      |   |
|   +---------------------------------------------------------------------|----------------------+   |
|                                                                         v                          |
|                                                    +---------------------------------------+       |
|                                                    |         POSTGRESQL 16 DATABASE        |       |
|                                                    | (Users, Patients, Encounters, Organs, |       |
|                                                    |  Consents, AuditLogs, AnomalyCases)   |       |
|                                                    +---------------------------------------+       |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## Data Schema & Relationships

### 1. Identity & Access Control
- `users`: UUID primary key, email, username, argon2 password hash, role_name, hospital_id.
- `roles`: `PATIENT`, `DOCTOR`, `HOSPITAL_ADMIN`, `REGULATOR`, `SYSTEM_ADMIN`.
- `user_roles`: Junction mapping for multi-institutional roles.

### 2. Clinical Network & Demographics
- `hospitals`: 5 connected clinical nodes (`HOSP-001` through `HOSP-005`).
- `patients`: Human-readable identifier (`PAT-2026-000001` through `PAT-2026-000020`), demographics, conditions, allergies, risk status.
- `patient_identifiers`: Alternate identity schemas (MRN, National IDs, Hackathon aliases `PAT-1001`, `PAT-1002`, `PAT-1003`).

### 3. Medical History & Longitudinal Timeline
- `encounters`: Outpatient, Inpatient, Emergency, Surgery, Consultation records.
- `diagnoses`: ICD-10 mapped diagnoses.
- `medications`: RxNorm structured prescriptions.
- `observations`: LOINC structured laboratory & vital measurements.
- `diagnostic_reports`: CT, Ultrasound, MRI, Pathology reports.
- `procedures`: CPT structured procedural interventions (e.g. `50220` Radical Nephrectomy).
- `medical_events`: Unified polymorphic event ledger.

### 4. Organ Traceability Matrix
- `organ_statuses`: Organ (`RIGHT_KIDNEY`, `LEFT_KIDNEY`, `LIVER`, `HEART`, `RIGHT_LUNG`, `LEFT_LUNG`, `PANCREAS`), Status (`PRESENT`, `ABSENT`, `ABNORMAL`, `TRANSPLANTED`, `POST_OPERATIVE`, `UNKNOWN`, `NEEDS_REVIEW`), confidence score, evidence citations.

### 5. Privacy, Governance & Compliance
- `consents`: Granular consent boundaries (`PROFILE`, `MEDICAL_HISTORY`, `ORGAN_HISTORY`, `FULL_AUTHORIZED_HISTORY`).
- `audit_logs`: Immutable append-only audit trail capturing actor, target patient, hospital, timestamp, IP, and reason.
- `anomaly_cases`: Human-reviewable compliance cases with evidence records.

---

## Core Hackathon Scenarios

| Patient ID | Name | Scenario Description | Expected Outcome |
| :--- | :--- | :--- | :--- |
| `PAT-1001` (`PAT-2026-000001`) | **Sarah Jenkins** | Multi-year longitudinal history across 3 hospitals (2024 CT, 2025 US, 2026 Labs). All organs intact. | **NORMAL** — Green badge, no anomalies. |
| `PAT-1002` (`PAT-2026-000002`) | **Michael Vance** | 2024 Renal cell carcinoma -> 2025 Documented Radical Nephrectomy (CPT 50220) with signed consent -> Right kidney surgically absent. | **VERIFIED** — Legitimate organ absence with procedural evidence. |
| `PAT-1003` (`PAT-2026-000003`) | **David Miller** | 2024 & 2025 Normal kidneys -> 2026 Emergency scan shows Right Kidney ABSENT with NO procedure code and NO consent. | **HIGH_RISK ANOMALY** — Red alert on dashboard, flagged for regulator review. |
