<div align="center">

# ORBIT Intelligence

**AI-Powered Patient Health & Organ Traceability Platform**

*Tracks longitudinal cross-hospital clinical timelines, verifies SHA-256 tamper-evident audit chains, fuses multimodal clinical evidence, and flags unexplained organ-status anomalies.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688?style=flat&logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-16-000000?style=flat&logo=nextdotjs&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=flat&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=flat&logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=flat&logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat)

</div>

---

## Overview

**ORBIT** addresses cross-hospital patient data fragmentation and unexplained organ traceability discrepancies across siloed healthcare networks.

When patients visit multiple healthcare systems over years, vital organ statuses and surgical histories can become fragmented across EMRs. ORBIT unifies longitudinal clinical records with verifiable audit trails and explainable AI risk scoring:

1. **Longitudinal Cross-Hospital History**: Aggregated chronological timeline of visits, diagnoses, prescriptions, lab observations, imaging reports, and procedures.
2. **Organ Health & Traceability Matrix**: Tracking of major organs (`RIGHT_KIDNEY`, `LEFT_KIDNEY`, `LIVER`, `HEART`, `RIGHT_LUNG`, `LEFT_LUNG`, `PANCREAS`) with verified status transitions (`PRESENT`, `ABSENT`, `ABNORMAL`, `TRANSPLANTED`, `POST_OPERATIVE`, `UNKNOWN`, `NEEDS_REVIEW`).
3. **Multimodal Evidence & Anomaly Detection**: Combines clinical NLP extraction, Isolation Forest / LOF anomaly ensemble scoring, biomarker trend evaluation, care-gap detection, and research imaging comparison into explainable risk assessments.
4. **Tamper-Evident Audit Ledger & Regulatory Workflows**: SHA-256 hash-chained audit logs, investigation case state machine, clinical alerts, and human-in-the-loop regulatory review dashboards.
5. **Granular Consent & Grounded Copilot**: Patient-controlled data-sharing boundaries, FHIR R4 mapping helpers, what-if simulator, and citation-backed AI copilot with prompt-injection defense.

> **IMPORTANT DISCLAIMER**: This is a prototype utilizing **STRICTLY SYNTHETIC DATA**. It does not claim real hospital, ABDM, NOTTO, government, or live clinical integration. AI outputs classify cases as *Normal*, *Review Required*, or *High-Risk / Unexplained Organ Status Anomaly*; final medical and legal decisions remain with authorized human clinicians.

---

## Synthetic Data & Core Evaluation Scenarios

The platform seeds **5 synthetic hospitals** and **20 synthetic patients** with multi-year clinical histories.

| Scenario | Patient ID | Alias | Name | Clinical Description | System Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Scenario 1** | `PAT-2026-000001` | `PAT-1001` | **Sarah Jenkins** | Multi-year intact history across 3 hospitals (2024 CT Scan at Metro Health, 2025 Renal Ultrasound at St. Jude, 2026 Normal Labs at Apex Labs). | **NORMAL** (Both kidneys & organs verified present) |
| **Scenario 2** | `PAT-2026-000002` | `PAT-1002` | **Michael Vance** | 2024 Renal cell carcinoma diagnosis -> 2025 Laparoscopic Radical Nephrectomy (`CPT 50220`) with signed consent -> Right kidney absent on post-op CT. | **VERIFIED CHANGE** (Legitimate organ absence backed by procedural evidence) |
| **Scenario 3** | `PAT-2026-000003` | `PAT-1003` | **David Miller** | 2024 CT & 2025 Ultrasound confirm bilateral kidneys present -> 2026 Emergency CT at Pacific Surgical Care shows Right Kidney **ABSENT** with **NO** procedure code, **NO** consent, and **NO** clinical note. | **HIGH-RISK ANOMALY** (Flagged on Regulatory Dashboard with algorithmic audit findings) |

---

## Demo Credentials & 1-Click Role Switcher

ORBIT includes a 1-click role switcher directly on the Login screen and navigation bar.

| Role | Demo Email | Password | Primary Capabilities |
| :--- | :--- | :--- | :--- |
| **Doctor** | `doctor@orbit.demo` | `Password123!` | Search patient directory, inspect longitudinal timelines, record organ status & encounters. |
| **Regulatory Officer** | `regulator@orbit.demo` | `Password123!` | Cross-hospital compliance dashboard, tamper-evident audit logs, review high-risk anomaly cases. |
| **Hospital Admin** | `admin@orbit.demo` | `Password123!` | Hospital network management, institutional data audits. |
| **Patient** | `patient@orbit.demo` | `Password123!` | Self-service profile (`PAT-1001`), organ health matrix, grant/revoke data-sharing consents. |

---

## Architecture & Monorepo Structure

```text
ORBIT/
├── backend/
│   ├── app/
│   │   ├── ai/                # NLP, anomaly ensemble, multimodal evidence fusion, grounded copilot
│   │   ├── api/v1/            # FastAPI REST endpoints (/auth, /patients, /encounters, /organ-status, /consents, /regulatory)
│   │   ├── audit/             # Append-only SHA-256 hash-chained audit ledger
│   │   ├── core/              # Config (pydantic-settings), Argon2 hashing, JWT, logging, middleware
│   │   ├── db/                # SQLAlchemy Base, Sessionmaker, Table Initializer
│   │   ├── integrations/      # HL7 FHIR R4 JSON resource mapping helpers
│   │   ├── models/            # Normalized PostgreSQL/SQLite models with UUIDs
│   │   ├── schemas/           # Pydantic v2 DTOs & request/response validation
│   │   ├── security/          # RBAC permissions & role checker dependencies
│   │   ├── services/          # Auth, Patient, Timeline, Organ, Consent, Investigation services
│   │   └── main.py            # FastAPI application entrypoint with /health and /ready probes
│   ├── tests/                 # Automated Pytest suite (81 test cases)
│   ├── seed.py                # Idempotent database seeder (5 hospitals, 20 patients, 4 demo accounts)
│   ├── Dockerfile
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── app/               # Next.js App Router pages (dashboard, patients, ai, alerts, audit, consents, hospitals, investigation, regulatory, simulator, login)
│   │   ├── components/        # Navbar, Sidebar, AppShell, Providers (TanStack Query + Auth)
│   │   ├── lib/               # API client, AuthContext, Utility functions
│   │   └── types/             # TypeScript interfaces matching backend models
│   ├── Dockerfile
│   └── package.json
│
├── docs/
│   ├── architecture.md        # Core technical architecture specifications
│   ├── ai/                    # AI architecture, data, evaluation, models & safety docs
│   ├── phase3/                # Accountability, ledger & investigation architecture
│   └── phase4/                # Multimodal & predictive AI architecture
├── docker-compose.yml         # Containerized Postgres 16, FastAPI backend & Next.js frontend
├── .env.example
├── LICENSE
└── README.md
```

---

## Quickstart Guide

### Option 1: Run with Docker Compose (Recommended)

```bash
# 1. Clone repository
git clone https://github.com/Pradhapkumar/ORBIT.git
cd ORBIT

# 2. Launch complete stack (Postgres + FastAPI + Next.js)
docker compose up --build
```
- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **Backend API Docs (Swagger)**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **API Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

### Option 2: Run Locally for Development

#### 1. Backend Setup
```bash
cd backend
python -m venv venv
# On Windows: venv\Scripts\activate | On Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

# Seed synthetic database (SQLite fallback or PostgreSQL)
python seed.py

# Run FastAPI backend
uvicorn app.main:app --reload --port 8000
```

#### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Automated Testing

The backend includes an automated pytest suite covering authentication, RBAC, patient timelines, organ tracking, SHA-256 audit ledger verification, NLP, anomaly models, and multimodal evidence fusion:

```bash
cd backend
python -m pytest tests/ -v
```

---

## License

This project is licensed under the [MIT License](LICENSE).
