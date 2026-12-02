# ORBIT Phase 2 — Responsible AI & Clinical Safety Guidelines

## 1. Core Operating Principles
1. **Database = Source of Truth**: Deterministic medical ledgers and verified cryptographic consents anchor all clinical events.
2. **AI = Decision Support & Prioritization**: The AI assists authorized clinicians and regulators by identifying longitudinal discrepancies and calculating explainable risk scores.
3. **Human = Final Authority**: All legal and medical determinations remain strictly with authorized human physicians and regulatory oversight committees.

## 2. Forbidden Outputs
The AI system is mathematically and linguistically constrained from outputting:
- ❌ *"ORGAN THEFT CONFIRMED"*
- ❌ *"DOCTOR IS GUILTY"*
- ❌ *"HOSPITAL IS GUILTY"*

## 3. Approved Clinical & Regulatory Output Classifications
- ✅ `NORMAL` (🟢 Stable longitudinal records)
- ✅ `VERIFIED_MEDICAL_CHANGE` (🔵 Legitimate surgical excision supported by procedure and consent)
- ✅ `REVIEW_REQUIRED` (🟡 Non-visualization, scan quality limitations, or data completeness gaps)
- ✅ `HIGH_RISK_ANOMALY` (🔴 Unexplained organ-status discrepancy without matching surgical code or consent)

## 4. Grounding & Anti-Hallucination Guardrails
- Clinical Copilot Q&A queries are strictly bounded to the patient's retrieved longitudinal records.
- When supporting evidence is absent, the system explicitly reports *"No supporting record found in the available authorized data."*
- Every response attaches verifiable citation references linking to specific timeline events and hospital records.
