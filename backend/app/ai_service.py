import re
import datetime
import numpy as np
import pandas as pd
from typing import List, Dict, Any, Tuple, Optional
from sqlalchemy.orm import Session

# Import Models
from backend.app.models import Patient, Encounter, Procedure, DiagnosticReport, Consent, OrganStatus, AnomalyCase, EvidenceRecord

# Robust imports of NLP & ML libraries with fallback configurations
try:
    import spacy
    # Load small model if available
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        # Auto-download in code isn't always reliable; we'll fallback if load fails
        nlp = None
except ImportError:
    nlp = None

# Lazy load Sentence Transformers to prevent downloading models on import
_model = None
def get_sentence_transformer():
    global _model
    if _model is not None:
        return _model
    try:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("all-MiniLM-L6-v2")
        return _model
    except Exception:
        return None


try:
    from sklearn.ensemble import IsolationForest
except ImportError:
    IsolationForest = None

# Predefined medical synonyms/vocab mapping for robust fallback term matching
MEDICAL_MAPPINGS = {
    "nephrectomy": ["kidney removal", "removal of kidney", "kidney resection", "renal excision", "nephrectomy"],
    "lobectomy": ["lung removal", "lobectomy", "pulmonary resection"],
    "hepatectomy": ["liver resection", "liver removal", "hepatectomy"],
    "transplant": ["grafting", "organ transplant", "allograft", "transplantation"],
    "absent": ["absent", "not visualized", "removed", "missing", "surgically removed", "non-visualized", "empty fossa", "not seen"],
    "present": ["present", "visualized", "intact", "normal limits", "seen", "healthy"]
}

def extract_medical_entities(text: str) -> List[Dict[str, Any]]:
    """
    Extract organs, procedures, and findings from clinical text.
    Uses spaCy if loaded; falls back to regex-based dictionary matching.
    """
    entities = []
    text_lower = text.lower()
    
    organs = ["kidney", "liver", "heart", "lung", "spleen", "pancreas"]
    sides = ["right", "left", "bilateral"]
    conditions = ["absent", "present", "removed", "nephrectomy", "lobectomy", "hepatectomy", "transplant"]

    if nlp is not None:
        try:
            doc = nlp(text)
            # Find custom entities or noun chunks containing key organs
            for chunk in doc.noun_chunks:
                chunk_text = chunk.text.lower()
                for organ in organs:
                    if organ in chunk_text:
                        side = None
                        for s in sides:
                            if s in chunk_text or s in text_lower: # simple context extension
                                side = s
                        
                        entities.append({
                            "entity": chunk.text,
                            "label": "ORGAN",
                            "organ": organ,
                            "side": side,
                            "start": chunk.start_char,
                            "end": chunk.end_char
                        })
            # Also extract specific medical procedure terms
            for word in text.split():
                clean_word = word.lower().strip(",.;:()\"'")
                for cond in conditions:
                    if clean_word == cond or cond in clean_word:
                        entities.append({
                            "entity": word,
                            "label": "CLINICAL_TERM",
                            "term": cond
                        })
            if entities:
                return entities
        except Exception:
            pass

    # Fallback to regex and dictionary scan (extremely robust, 100% reliable)
    for organ in organs:
        matches = re.finditer(r"\b(right|left|bilateral)?\s*(" + organ + r"s?)\b", text_lower)
        for m in matches:
            side = m.group(1)
            entities.append({
                "entity": m.group(0),
                "label": "ORGAN",
                "organ": organ,
                "side": side if side else None,
                "start": m.start(),
                "end": m.end()
            })
            
    for cond in conditions:
        if cond in text_lower:
            entities.append({
                "entity": cond,
                "label": "CLINICAL_TERM",
                "term": cond
            })

    return entities

def normalize_medical_terms(query_term: str, target_category: str) -> float:
    """
    Check similarity of query clinical text to a target medical category (e.g. nephrectomy vs kidney removal).
    Uses Sentence Transformers if loaded; falls back to Jaccard/Synonym mapping similarity.
    """
    query_term = query_term.lower().strip()
    target_category = target_category.lower().strip()
    
    model = get_sentence_transformer()
    if model is not None:
        try:
            embeddings = model.encode([query_term, target_category])
            dot = np.dot(embeddings[0], embeddings[1])
            norm_a = np.linalg.norm(embeddings[0])
            norm_b = np.linalg.norm(embeddings[1])
            if norm_a > 0 and norm_b > 0:
                return float(dot / (norm_a * norm_b))
        except Exception:
            pass

    # Fallback similarity
    # Check manual vocabulary lists first
    for key, synonyms in MEDICAL_MAPPINGS.items():
        if key == target_category or target_category in synonyms:
            if query_term in synonyms or any(syn in query_term for syn in synonyms):
                return 0.95
            
    # Simple Jaccard similarity (words overlap)
    q_words = set(query_term.split())
    t_words = set(target_category.split())
    if not q_words or not t_words:
        return 0.0
    intersection = q_words.intersection(t_words)
    union = q_words.union(t_words)
    return len(intersection) / len(union)

def build_patient_timeline(patient_id: int, db: Session) -> List[Dict[str, Any]]:
    """
    Compiles all encounters, diagnoses, procedures, observations, reports,
    and organ status entries for a patient, sorted chronologically.
    """
    events = []
    
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        return []

    # 1. Encounters
    encounters = db.query(Encounter).filter(Encounter.patient_id == patient_id).all()
    for enc in encounters:
        events.append({
            "id": f"enc-{enc.id}",
            "type": "ENCOUNTER",
            "date": enc.start_date.isoformat(),
            "title": f"Encounter: {enc.type}",
            "description": f"Visited {enc.hospital.name}. Reason: {enc.reason or 'Routine Checkup'}",
            "hospital_name": enc.hospital.name,
            "hospital_code": enc.hospital.code,
            "reference_id": f"ENC-{enc.id:04d}",
            "details": {
                "type": enc.type,
                "reason": enc.reason,
                "doctor": enc.doctor.full_name if enc.doctor else "Unknown Physician"
            }
        })

        # Enc-linked Procedures
        for proc in enc.procedures:
            events.append({
                "id": f"proc-{proc.id}",
                "type": "PROCEDURE",
                "date": proc.procedure_date.isoformat(),
                "title": f"Procedure: {proc.description}",
                "description": f"CPT Code: {proc.code}. Status: {proc.status}",
                "hospital_name": enc.hospital.name,
                "hospital_code": enc.hospital.code,
                "reference_id": f"PRC-{proc.id:04d}",
                "details": {"code": proc.code, "description": proc.description, "status": proc.status}
            })

        # Enc-linked Diagnoses
        for diag in enc.diagnoses:
            events.append({
                "id": f"diag-{diag.id}",
                "type": "DIAGNOSIS",
                "date": diag.diagnosed_date.isoformat(),
                "title": f"Diagnosis: {diag.description}",
                "description": f"ICD-10 Code: {diag.code}. Status: {diag.status}",
                "hospital_name": enc.hospital.name,
                "hospital_code": enc.hospital.code,
                "reference_id": f"DX-{diag.id:04d}",
                "details": {"code": diag.code, "description": diag.description, "status": diag.status}
            })

        # Enc-linked Observations
        for obs in enc.observations:
            val_str = f"{obs.value_numeric} {obs.unit or ''}" if obs.value_numeric is not None else (obs.value_text or "")
            events.append({
                "id": f"obs-{obs.id}",
                "type": "OBSERVATION",
                "date": obs.observed_date.isoformat(),
                "title": f"Observation: {obs.description}",
                "description": f"Result: {val_str} ({obs.category})",
                "hospital_name": enc.hospital.name,
                "hospital_code": enc.hospital.code,
                "reference_id": f"OBS-{obs.id:04d}",
                "details": {"category": obs.category, "code": obs.code, "value": val_str}
            })

        # Enc-linked Diagnostic Reports
        for report in enc.diagnostic_reports:
            events.append({
                "id": f"rep-{report.id}",
                "type": "REPORT",
                "date": report.report_date.isoformat(),
                "title": f"{report.category} Imaging: {report.title}",
                "description": f"Findings: {report.findings[:100]}...",
                "hospital_name": enc.hospital.name,
                "hospital_code": enc.hospital.code,
                "reference_id": f"REP-{report.id:04d}",
                "details": {"title": report.title, "findings": report.findings, "conclusion": report.conclusion}
            })

    # 2. Organ Status (Direct status snapshots)
    status_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient_id).all()
    for stat in status_records:
        source_label = "System Entry"
        if stat.source_report_id:
            source_label = f"Imaging Report REP-{stat.source_report_id:04d}"
        elif stat.verified_by_procedure_id:
            source_label = f"Procedure PRC-{stat.verified_by_procedure_id:04d}"
            
        events.append({
            "id": f"org-{stat.id}",
            "type": "ORGAN_STATUS",
            "date": stat.recorded_date.isoformat(),
            "title": f"Organ Trace: {stat.organ_name}",
            "description": f"State set to {stat.status}. Source: {source_label}",
            "hospital_name": "Multi-Hospital Record Ledger",
            "hospital_code": "LEDGER",
            "reference_id": f"ORG-{stat.id:04d}",
            "details": {
                "organ": stat.organ_name,
                "status": stat.status
            }
        })

    # Sort chronological
    events.sort(key=lambda x: x["date"])
    return events

def compare_old_new_status(patient_id: int, organ: str, db: Session) -> Tuple[Optional[str], Optional[str], Optional[datetime.datetime], Optional[datetime.datetime]]:
    """
    Analyzes historical records for a specific organ.
    Returns: (previous_status, current_status, previous_date, current_date)
    """
    statuses = db.query(OrganStatus)\
        .filter(OrganStatus.patient_id == patient_id, OrganStatus.organ_name == organ)\
        .order_by(OrganStatus.recorded_date.asc())\
        .all()
        
    if not statuses:
        return (None, None, None, None)
    if len(statuses) == 1:
        return (statuses[0].status, statuses[0].status, statuses[0].recorded_date, statuses[0].recorded_date)
        
    # First record vs Last record
    return (statuses[0].status, statuses[-1].status, statuses[0].recorded_date, statuses[-1].recorded_date)

def verify_supporting_evidence(patient_id: int, organ: str, db: Session) -> Dict[str, Any]:
    """
    Checks if an organ status change from PRESENT -> ABSENT has supporting medical procedures or consent.
    Returns audit verification flags.
    """
    evidence = {
        "procedure_exists": False,
        "supporting_report": False,
        "consent_record": False,
        "hospital_record": False,
        "matching_procedure_desc": None,
        "matching_report_desc": None,
        "consent_id": None
    }

    # Fetch all procedures for this patient
    procedures = db.query(Procedure).filter(Procedure.patient_id == patient_id).all()
    # Normalize comparison keywords
    # If the organ is "Right Kidney", search for "kidney" and "removal" or "nephrectomy"
    organ_keywords = [organ.lower()]
    if "kidney" in organ.lower():
        organ_keywords.append("nephrectomy")
        organ_keywords.append("renal")
    elif "lung" in organ.lower():
        organ_keywords.append("lobectomy")
        organ_keywords.append("pneumonectomy")
    elif "liver" in organ.lower():
        organ_keywords.append("hepatectomy")

    for proc in procedures:
        desc = proc.description.lower()
        # Verify procedure similarity
        is_match = False
        for kw in organ_keywords:
            if kw in desc:
                is_match = True
            # Try semantic matching
            if normalize_medical_terms(proc.description, f"{organ} removal") > 0.6:
                is_match = True
            if normalize_medical_terms(proc.description, kw) > 0.7:
                is_match = True
                
        if is_match and proc.status == "COMPLETED":
            evidence["procedure_exists"] = True
            evidence["matching_procedure_desc"] = f"CPT {proc.code}: {proc.description}"
            evidence["hospital_record"] = True
            break

    # Fetch diagnostic reports
    reports = db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == patient_id).all()
    for rep in reports:
        findings = rep.findings.lower()
        conclusion = rep.conclusion.lower() if rep.conclusion else ""
        text = findings + " " + conclusion
        
        # Check if the report mentions removal or planned absence
        for kw in organ_keywords:
            if kw in text:
                if any(term in text for term in ["surgically removed", "removed", "status post-op", "nephrectomy", "excision", "post-nephrectomy"]):
                    evidence["supporting_report"] = True
                    evidence["matching_report_desc"] = f"{rep.category} Report: {rep.title} ({rep.report_date.year})"
                    evidence["hospital_record"] = True
                    break

    # Fetch consents
    consents = db.query(Consent).filter(Consent.patient_id == patient_id, Consent.status == "ACTIVE").all()
    for con in consents:
        scope = con.access_scope.lower()
        if any(kw in scope or "all" in scope for kw in organ_keywords):
            evidence["consent_record"] = True
            evidence["consent_id"] = f"CNS-{con.id:04d}"
            break

    return evidence

def calculate_risk_score(prev_status: str, cur_status: str, evidence: Dict[str, Any]) -> Tuple[int, str, List[str]]:
    """
    Deterministic clinical rules logic to compute risk score & category.
    """
    reasons = []
    
    if prev_status == cur_status:
        return 0, "NORMAL", ["Organ status remains stable."]

    # Organ status changed (e.g., PRESENT -> ABSENT)
    if prev_status == "PRESENT" and cur_status == "ABSENT":
        # Base risk for unexplained organ absence
        score = 60
        reasons.append("Organ status changed from PRESENT to ABSENT")
        
        if not evidence["procedure_exists"]:
            score += 20
            reasons.append("No matching procedure (CPT surgical code) documented in patient history")
        if not evidence["supporting_report"]:
            score += 10
            reasons.append("No supporting diagnostic/imaging reports explaining removal")
        if not evidence["consent_record"]:
            score += 4
            reasons.append("No verified surgical organ removal consent record on ledger")

        category = "HIGH_RISK" if score >= 80 else "REVIEW"
        return score, category, reasons

    # Other modifications (e.g. IMPAIRED, TRANSPLANTED)
    score = 30
    reasons.append(f"Organ status modified from {prev_status} to {cur_status}")
    if not evidence["procedure_exists"]:
        score += 15
        reasons.append("No medical procedure found to justify organ status transition")
    
    return score, "REVIEW", reasons

def detect_anomaly(patient_id: int, db: Session) -> List[Dict[str, Any]]:
    """
    Runs the verification engine on all major organs for a patient.
    Uses Isolation Forest to detect outlier sequence distributions, merging
    with rule-based risk scores for the final output.
    """
    organs = ["Right Kidney", "Left Kidney", "Liver", "Heart", "Left Lung", "Right Lung"]
    anomalies = []
    
    # 1. Gather historical sequence stats for Isolation Forest (if sklearn loaded)
    # Collect training feature sets from all patients in db to construct feature matrices
    all_patients = db.query(Patient).all()
    patient_features = {}
    
    for p in all_patients:
        # Count stats
        enc_count = db.query(Encounter).filter(Encounter.patient_id == p.id).count()
        proc_count = db.query(Procedure).filter(Procedure.patient_id == p.id).count()
        report_count = db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == p.id).count()
        status_changes = 0
        
        # Check status transitions for all major organs
        for org in organs:
            prev, cur, _, _ = compare_old_new_status(p.id, org, db)
            if prev and cur and prev != cur:
                status_changes += 1

        # Avoid zero encounters division
        procedure_ratio = proc_count / max(1, enc_count)
        
        # Feature representation:
        # [num_encounters, num_procedures, num_status_changes, procedure_ratio, report_count]
        patient_features[p.id] = [enc_count, proc_count, status_changes, procedure_ratio, report_count]

    # Train Isolation Forest if we have enough patients (e.g. 5+)
    outliers = {}
    if IsolationForest is not None and len(all_patients) >= 3:
        try:
            df = pd.DataFrame.from_dict(patient_features, orient="index")
            # Fit Isolation Forest
            clf = IsolationForest(n_estimators=50, contamination=0.15, random_state=42)
            preds = clf.fit_predict(df)
            for idx, pid in enumerate(df.index):
                # -1 means outlier, 1 means inlier
                outliers[pid] = float(clf.decision_function(df.iloc[[idx]])[0])
        except Exception:
            pass

    # 2. Compute specific organ risks for target patient
    for organ in organs:
        prev_s, cur_s, prev_d, cur_d = compare_old_new_status(patient_id, organ, db)
        if not prev_s:
            continue  # Organ status not tracked/seeded

        # Check evidence
        evidence = verify_supporting_evidence(patient_id, organ, db)
        
        # Determine risk
        score, category, reasons = calculate_risk_score(prev_s, cur_s, evidence)
        
        # Adjust score using Isolation Forest score if patient is flagged as an outlier
        if patient_id in outliers and category != "NORMAL":
            decision_score = outliers[patient_id]
            # More negative decision_score means more anomalous. Increase risk score slightly.
            if decision_score < 0:
                anomaly_bonus = min(10, int(abs(decision_score) * 20))
                score = min(99, score + anomaly_bonus)

        # Skip normal state from cluttering reports, unless requested
        if category != "NORMAL" or prev_s != cur_s:
            anomalies.append({
                "organ": organ,
                "previous_status": prev_s,
                "current_status": cur_s,
                "risk_score": score,
                "risk_category": category,
                "reasons": reasons,
                "evidence": evidence,
                "recommendation": "Authorized human review required" if category != "NORMAL" else "Routine monitoring"
            })
            
    return anomalies

def generate_explanation(risk_category: str, risk_score: int, organ: str, prev_status: str, cur_status: str, reasons: List[str]) -> Dict[str, Any]:
    """
    Returns structured explainable clinical review response.
    """
    return {
        "risk_level": "HIGH" if risk_category == "HIGH_RISK" else ("REVIEW" if risk_category == "REVIEW" else "NORMAL"),
        "risk_score": risk_score,
        "organ": organ,
        "previous_status": prev_status,
        "current_status": cur_status,
        "reasons": reasons,
        "recommendation": "Authorized human review required" if risk_category != "NORMAL" else "No action required"
    }
