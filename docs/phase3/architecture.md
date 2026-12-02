# ORBIT Phase 3 — Trust, Evidence, Investigation & Accountability Engine

## Architecture Overview

Phase 3 transforms ORBIT into a **full accountability and regulatory investigation platform** with cryptographic integrity guarantees, a complete case workflow engine, real-time clinical alerts, and downloadable regulatory reports.

---

## 1. Tamper-Evident Audit Ledger (`backend/app/audit/ledger.py`)

### Hash Chain Algorithm

```
Entry N hash = SHA-256(
    entry_id + action + entity_type + entity_id + actor_user_id +
    patient_id + reason + created_at + previous_chain_hash
)

Chain Hash N = SHA-256( EntryHash_N : ChainHash_{N-1} )
```

- **Genesis block**: `previous_hash = "GENESIS"` for the first entry
- **Zero-schema-change**: chain hash is embedded in the `reason` field with a `||HASH:` separator (prototype mode)
- **Verification**: `AuditLedger.verify_chain(db, limit)` re-computes all hashes and reports broken links

### Tamper Detection

Any retroactive modification of an audit entry (action, actor, reason, entity) causes all subsequent chain hashes to invalidate, making tampering immediately detectable.

---

## 2. Investigation Workflow Engine (`backend/app/services/investigation_service.py`)

### State Machine

```
PENDING_REVIEW
    ├─▶ UNDER_INVESTIGATION
    │       ├─▶ EVIDENCE_REQUESTED ─▶ UNDER_INVESTIGATION
    │       ├─▶ ESCALATED ─▶ UNDER_INVESTIGATION
    │       ├─▶ RESOLVED_NORMAL ■
    │       ├─▶ RESOLVED_ANOMALY ■
    │       └─▶ CLOSED ■
    ├─▶ RESOLVED_NORMAL ■
    └─▶ CLOSED ■
```

- **Terminal states**: `RESOLVED_NORMAL`, `RESOLVED_ANOMALY`, `CLOSED`
- **Legacy label support**: `REQUEST_EVIDENCE → EVIDENCE_REQUESTED`, `ESCALATE → ESCALATED`, `MARK_EXPLAINED → RESOLVED_NORMAL`
- **Every transition** is logged to the tamper-evident audit ledger

---

## 3. Cross-Hospital Integrity Engine (`backend/app/ai/integrity/cross_hospital_checker.py`)

### Detection Capabilities

| Finding Type | Severity | Detection Method |
|---|---|---|
| `ORGAN_STATUS_CONFLICT` | CRITICAL | Same organ with contradictory status at 2+ hospitals within 30 days |
| `PROCEDURE_WITHOUT_CONSENT` | CRITICAL | Surgical keyword procedure with no active patient consent |
| `UNEXPLAINED_TEMPORAL_GAP` | WARNING | >180-day gap with organ status change and no discharge summaries |
| `DUPLICATE_ENCOUNTER` | WARNING | Overlapping hospital stays at different hospitals |
| `IDENTITY_INCONSISTENCY` | CRITICAL | Demographic field mismatch (DOB, blood group, gender) across hospitals |

---

## 4. Real-Time Alert Engine (`backend/app/ai/alerts/alert_engine.py`)

### Alert Types

| Type | Severity | Trigger |
|---|---|---|
| `HIGH_RISK_ANOMALY` | CRITICAL | Risk score ≥ 70 + unexplained organ status change |
| `CROSS_HOSPITAL_CONFLICT` | CRITICAL | Cross-hospital integrity engine CRITICAL finding |
| `ORGAN_STATUS_CHANGE` | HIGH/MEDIUM | Any organ status change |
| `CONSENT_EXPIRING` | HIGH/MEDIUM | Consent expires within 30 days (HIGH if ≤7) |
| `AUDIT_CHAIN_COMPROMISED` | CRITICAL | Hash chain verification detects broken links |

---

## 5. Regulatory Report Generator (`backend/app/ai/reporting/report_generator.py`)

### Report Contents

1. **Executive Summary** — Plain-language case synopsis
2. **Case Metadata** — Structured table with IDs, dates, risk category
3. **AI Risk Breakdown** — Contributing factors with weights
4. **Evidence Timeline** — Numbered, supporting vs. contradicting
5. **Cross-Hospital Integrity** — All findings with recommendations
6. **Audit Trail Excerpt** — Last 10 audit events
7. **Disclaimer** — Human authority reminder

Reports are available as:
- **JSON** (via API `/api/v1/investigation/{case_id}/report`)
- **Markdown** (downloadable `.md` file via frontend)

---

## 6. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/v1/investigation/cases` | List all cases with filters |
| `POST` | `/api/v1/investigation/{id}/transition` | Transition case status |
| `POST` | `/api/v1/investigation/{id}/evidence` | Add evidence record |
| `GET` | `/api/v1/investigation/{id}/report` | Generate full regulatory report |
| `GET` | `/api/v1/integrity/{patient_id}` | Cross-hospital integrity check |
| `GET` | `/api/v1/alerts` | Real-time clinical alerts |
| `GET` | `/api/v1/alerts/summary` | Alert counts by severity |
| `POST` | `/api/v1/alerts/{id}/read` | Mark alert as read |
| `GET` | `/api/v1/audit/verify-chain` | Verify audit ledger hash chain |

---

## 7. Frontend Routes

| Route | Description |
|---|---|
| `/alerts` | Real-time clinical alerts dashboard with severity filters |
| `/patients/[id]/integrity` | Cross-hospital integrity check report |
| `/investigation/[id]` | Case workspace (Evidence Graph / Review / Add Evidence tabs) |
| `/investigation/[id]/report` | Full regulatory investigation report |
| `/audit/chain` | Audit ledger hash chain verification |
