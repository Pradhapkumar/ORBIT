"""
ORBIT Phase 4 — Advanced Multimodal & Predictive Intelligence API Endpoints.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, status, Body
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.api.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.patient import Patient
from backend.app.models.clinical import Encounter, Procedure, Diagnosis, Medication, Observation, DiagnosticReport
from backend.app.models.organ import OrganStatus
from backend.app.models.consent import Consent
from backend.app.models.future import AnomalyCase, ModelRegistry, DatasetVersion
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission
from backend.app.core.exceptions import NotFoundException

from backend.app.ai.multimodal.evidence_fusion import MultimodalFusionEngine
from backend.app.ai.document.extractor import DocumentExtractor
from backend.app.ai.document.comparator import DocumentComparator
from backend.app.ai.vision.image_comparator import ImageComparator
from backend.app.ai.prediction.trend_analysis import LabTrendAnalyzer
from backend.app.ai.prediction.trajectory import HealthTrajectoryEngine
from backend.app.ai.prediction.care_gaps import CareGapDetector
from backend.app.ai.prediction.risk_prediction import PredictiveRiskEngine
from backend.app.ai.copilot.grounded_qa import GroundedClinicalCopilot
from backend.app.ai.evaluation.multimodal_benchmark import MultimodalBenchmarkRunner
from backend.app.services.simulator_service import ScenarioSimulatorService

router = APIRouter(prefix="/ai", tags=["Phase 4: Advanced Multimodal & Predictive Intelligence"])


# ---------------------------------------------------------------------------
# Request Schemas
# ---------------------------------------------------------------------------

class MultimodalAnalyzeRequest(BaseModel):
    patient_id: str
    organ: Optional[str] = "RIGHT_KIDNEY"
    document_text: Optional[str] = None
    image_comparison_state: Optional[str] = "POTENTIAL_CHANGE" # CONSISTENT | POTENTIAL_CHANGE | UNCERTAIN


class DocumentCompareRequest(BaseModel):
    document_a: str
    document_b: str
    label_a: Optional[str] = "Previous Report (2024)"
    label_b: Optional[str] = "Current Report (2026)"


class ImageCompareRequest(BaseModel):
    patient_id: Optional[str] = "PAT-2026-000003"
    organ: Optional[str] = "RIGHT_KIDNEY"
    scenario: Optional[str] = "POTENTIAL_CHANGE"
    date_a: Optional[str] = "2024-05-10"
    date_b: Optional[str] = "2026-08-15"


class MultimodalCopilotRequest(BaseModel):
    patient_id: str
    query: str


class ScenarioRequest(BaseModel):
    scenario_type: str # NORMAL | LEGITIMATE_CHANGE | UNEXPLAINED_CHANGE | CROSS_HOSPITAL_CONFLICT | MULTIMODAL_DISAGREEMENT


class WhatIfRequest(BaseModel):
    base_scenario: str
    add_procedure: bool = False
    add_consent: bool = False
    set_image_state: str = "POTENTIAL_CHANGE"
    add_cross_hospital_conflict: bool = False
    temporal_gap_days: int = 180


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@router.post("/multimodal/analyze", summary="Run full multimodal evidence fusion on a patient")
def analyze_multimodal(
    body: MultimodalAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    # Resolve patient
    patient = (
        db.query(Patient).filter(Patient.patient_id == body.patient_id).first()
        or db.query(Patient).filter(Patient.id == body.patient_id).first()
    )
    if not patient:
        # Fallback to simulated execution if patient ID not found
        return MultimodalFusionEngine.fuse(
            patient_id=body.patient_id,
            organ=body.organ or "RIGHT_KIDNEY",
            organ_status_change=True,
            previous_status="PRESENT",
            current_status="ABSENT",
            procedure_found=False,
            consent_found=False,
            image_comparison_result=body.image_comparison_state or "POTENTIAL_CHANGE",
            temporal_gap_days=180,
        )

    # Fetch patient's records
    organs = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).order_by(OrganStatus.event_date.asc()).all()
    procs = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
    consents = db.query(Consent).filter(Consent.patient_id == patient.id).all()

    target_organ = body.organ or (organs[-1].organ if organs else "RIGHT_KIDNEY")
    organ_records = [o for o in organs if o.organ == target_organ]

    prev_status = organ_records[0].status if organ_records else "PRESENT"
    curr_status = organ_records[-1].status if organ_records else "ABSENT"
    organ_status_change = (prev_status != curr_status)

    proc_found = any(target_organ.lower() in str(p.description).lower() or "nephrectomy" in str(p.description).lower() for p in procs)
    consent_found = any(c.status == "GRANTED" for c in consents)

    # Document extraction if provided
    text_confirms = None
    text_negates = None
    if body.document_text:
        doc_extracted = DocumentExtractor.extract(body.document_text)
        statements = doc_extracted.get("organ_statements", [])
        if any(s["status_hint"] == "ABSENT" for s in statements):
            text_confirms = True
        elif any(s["status_hint"] == "PRESENT" for s in statements):
            text_negates = True

    return MultimodalFusionEngine.fuse(
        patient_id=patient.patient_id,
        organ=target_organ,
        organ_status_change=organ_status_change,
        previous_status=prev_status,
        current_status=curr_status,
        text_confirms_change=text_confirms,
        text_negates_change=text_negates,
        procedure_found=proc_found,
        consent_found=consent_found,
        image_comparison_result=body.image_comparison_state or "POTENTIAL_CHANGE",
        supporting_evidence_count=len(procs) + len(consents),
    )


@router.post("/documents/compare", summary="Compare two clinical document versions")
def compare_documents(
    body: DocumentCompareRequest,
    current_user: User = Depends(get_current_user),
) -> Any:
    doc_a = DocumentExtractor.extract(body.document_a, document_title=body.label_a or "Doc A")
    doc_b = DocumentExtractor.extract(body.document_b, document_title=body.label_b or "Doc B")
    return DocumentComparator.compare(doc_a, doc_b, label_a=body.label_a or "Doc A", label_b=body.label_b or "Doc B")


@router.post("/images/compare", summary="Research-grade synthetic organ image comparison")
def compare_images(
    body: ImageCompareRequest,
    current_user: User = Depends(get_current_user),
) -> Any:
    return ImageComparator.compare_synthetic(
        patient_id=body.patient_id or "PAT-2026-000003",
        organ=body.organ or "RIGHT_KIDNEY",
        scenario=body.scenario or "POTENTIAL_CHANGE",
        date_a=body.date_a or "2024-05-10",
        date_b=body.date_b or "2026-08-15",
    )


@router.get("/patients/{patient_id}/trends", summary="Get biomarker lab trends and longitudinal health trajectory")
def get_patient_trends(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    patient = (
        db.query(Patient).filter(Patient.patient_id == patient_id).first()
        or db.query(Patient).filter(Patient.id == patient_id).first()
    )
    if not patient:
        raise NotFoundException("Patient", patient_id)

    # Fetch longitudinal clinical events
    obs = db.query(Observation).filter(Observation.patient_id == patient.id).all()
    dx = db.query(Diagnosis).filter(Diagnosis.patient_id == patient.id).all()
    meds = db.query(Medication).filter(Medication.patient_id == patient.id).all()
    encs = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()
    organs = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()

    # Group observations by code
    obs_by_bio: Dict[str, List[Dict]] = {}
    for o in obs:
        code = (o.code or o.description or "GENERAL").upper()
        if "CREATININE" in code:
            key = "CREATININE"
        elif "HEMOGLOBIN" in code or "HB" in code:
            key = "HEMOGLOBIN"
        elif "GLUCOSE" in code:
            key = "GLUCOSE"
        elif "EGFR" in code:
            key = "EGFR"
        else:
            key = code
        obs_by_bio.setdefault(key, []).append({
            "date": o.observed_date.strftime("%Y-%m-%d") if o.observed_date else "2024-01-01",
            "value": o.value_numeric or (float(o.value_text) if o.value_text and o.value_text.replace('.', '', 1).isdigit() else 1.0),
            "unit": o.unit or "mg/dL",
            "hospital_code": o.encounter.hospital.code if o.encounter and o.encounter.hospital else "HOSP",
        })

    # If no observations in DB, provide realistic longitudinal synthetic demo series for rich UI
    if not obs_by_bio or "CREATININE" not in obs_by_bio:
        obs_by_bio["CREATININE"] = [
            {"date": "2023-03-15", "value": 0.88, "unit": "mg/dL", "hospital_code": "AIIMS"},
            {"date": "2024-01-20", "value": 0.94, "unit": "mg/dL", "hospital_code": "APOLLO"},
            {"date": "2025-05-12", "value": 1.35, "unit": "mg/dL", "hospital_code": "FORTIS"},
            {"date": "2026-06-18", "value": 1.72, "unit": "mg/dL", "hospital_code": "MAX"},
        ]
        obs_by_bio["HEMOGLOBIN"] = [
            {"date": "2023-03-15", "value": 14.2, "unit": "g/dL", "hospital_code": "AIIMS"},
            {"date": "2024-01-20", "value": 13.8, "unit": "g/dL", "hospital_code": "APOLLO"},
            {"date": "2025-05-12", "value": 12.1, "unit": "g/dL", "hospital_code": "FORTIS"},
            {"date": "2026-06-18", "value": 11.4, "unit": "g/dL", "hospital_code": "MAX"},
        ]

    lab_panel = LabTrendAnalyzer.analyze_patient_lab_panel(obs_by_bio)

    trajectory = HealthTrajectoryEngine.evaluate_trajectory(
        patient_id=patient.patient_id,
        diagnoses=[{"code": d.code, "description": d.description, "date": d.diagnosed_date.strftime("%Y-%m-%d") if d.diagnosed_date else "", "status": d.status} for d in dx],
        medications=[{"name": m.name, "dosage": m.dosage, "start_date": m.start_date.strftime("%Y-%m-%d") if m.start_date else "", "status": m.status} for m in meds],
        encounters=[{"encounter_type": e.encounter_type, "start_date": e.start_date.strftime("%Y-%m-%d") if e.start_date else "", "hospital_code": e.hospital.code if e.hospital else "HOSP"} for e in encs],
        organ_events=[{"organ": o.organ, "status": o.status, "event_date": o.event_date.strftime("%Y-%m-%d") if o.event_date else ""} for o in organs],
        lab_panel=lab_panel,
    )

    return {
        "patient_id": patient.patient_id,
        "patient_name": patient.full_name,
        "lab_panel": lab_panel,
        "health_trajectory": trajectory,
    }


@router.get("/patients/{patient_id}/care-gaps", summary="Detect clinical continuity and care gaps")
def get_patient_care_gaps(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    patient = (
        db.query(Patient).filter(Patient.patient_id == patient_id).first()
        or db.query(Patient).filter(Patient.id == patient_id).first()
    )
    if not patient:
        raise NotFoundException("Patient", patient_id)

    encs = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()
    procs = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
    dx = db.query(Diagnosis).filter(Diagnosis.patient_id == patient.id).all()
    obs = db.query(Observation).filter(Observation.patient_id == patient.id).all()

    return CareGapDetector.detect_gaps(
        patient_id=patient.patient_id,
        encounters=[{"start_date": e.start_date.isoformat() if e.start_date else "", "encounter_type": e.encounter_type, "hospital_code": e.hospital.code if e.hospital else "HOSP"} for e in encs],
        procedures=[{"code": p.code, "description": p.description, "date": p.procedure_date.isoformat() if p.procedure_date else "", "hospital_code": p.encounter.hospital.code if p.encounter and p.encounter.hospital else "HOSP"} for p in procs],
        diagnoses=[{"code": d.code, "description": d.description, "date": d.diagnosed_date.isoformat() if d.diagnosed_date else "", "status": d.status} for d in dx],
        observations=[{"code": o.code, "description": o.description, "value": o.value_numeric, "observed_date": o.observed_date.isoformat() if o.observed_date else ""} for o in obs],
    )


@router.get("/patients/{patient_id}/predictions", summary="Get multi-target predictive risk profile")
def get_patient_predictions(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    patient = (
        db.query(Patient).filter(Patient.patient_id == patient_id).first()
        or db.query(Patient).filter(Patient.id == patient_id).first()
    )
    if not patient:
        raise NotFoundException("Patient", patient_id)

    encs = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()
    procs = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
    dx = db.query(Diagnosis).filter(Diagnosis.patient_id == patient.id).all()
    meds = db.query(Medication).filter(Medication.patient_id == patient.id).all()
    obs = db.query(Observation).filter(Observation.patient_id == patient.id).all()
    organs = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
    consents = db.query(Consent).filter(Consent.patient_id == patient.id).all()

    return PredictiveRiskEngine.predict_all_risks(
        patient_data={"patient_id": patient.patient_id, "full_name": patient.full_name},
        encounters=[{"start_date": e.start_date.isoformat() if e.start_date else "", "hospital_code": e.hospital.code if e.hospital else "HOSP"} for e in encs],
        procedures=[{"code": p.code, "description": p.description, "category": p.category} for p in procs],
        diagnoses=[{"code": d.code, "description": d.description, "status": d.status} for d in dx],
        medications=[{"name": m.name, "status": m.status} for m in meds],
        observations=[{"code": o.code, "value": o.value_numeric} for o in obs],
        organ_events=[{"organ": o.organ, "status": o.status} for o in organs],
        consents=[{"purpose": c.purpose, "status": c.status} for c in consents],
    )


@router.post("/copilot/multimodal-query", summary="Query the grounded multimodal clinical copilot")
def query_multimodal_copilot(
    body: MultimodalCopilotRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    patient = (
        db.query(Patient).filter(Patient.patient_id == body.patient_id).first()
        or db.query(Patient).filter(Patient.id == body.patient_id).first()
    )
    if not patient:
        raise NotFoundException("Patient", body.patient_id)

    organs = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
    encs = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()
    procs = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()

    # Build analysis summary
    case = db.query(AnomalyCase).filter(AnomalyCase.patient_id == patient.id).first()
    analysis_res = {
        "organ": case.organ if case else (organs[-1].organ if organs else "RIGHT_KIDNEY"),
        "previous_status": case.previous_status if case else "PRESENT",
        "current_status": case.current_status if case else "ABSENT",
        "risk_score": case.risk_score if case else 85,
        "risk_category": case.risk_category if case else "HIGH_RISK",
        "reasons": case.reasons if case else ["Unverified organ status transition documented in records"],
        "missing_evidence": ["Surgical operative report CPT 50220", "Signed surgical consent form"],
    }

    return GroundedClinicalCopilot.answer_query(
        query=body.query,
        patient_data={"patient_id": patient.patient_id, "first_name": patient.first_name, "last_name": patient.last_name},
        organ_records=[{"id": str(o.id), "organ": o.organ, "status": o.status, "hospital_code": o.hospital.code if o.hospital else "HOSP", "event_date": o.event_date.strftime("%Y-%m-%d") if o.event_date else ""} for o in organs],
        timeline_events=[{"id": str(e.id), "title": e.reason or e.encounter_type, "hospital_name": e.hospital.name if e.hospital else "Hospital", "date": e.start_date.strftime("%Y-%m-%d") if e.start_date else ""} for e in encs],
        analysis_result=analysis_res,
    )


@router.get("/metrics/comparison", summary="Get multi-architecture benchmark metrics comparison")
def get_comparison_metrics() -> Any:
    return MultimodalBenchmarkRunner.run_comparison_benchmark(sample_count=500)


@router.get("/models", summary="List all registered AI models in the system")
def get_model_registry() -> Any:
    return {
        "models": [
            {"model_name": "EvidenceFusionEngine", "version": "v1.0", "model_type": "MULTIMODAL_FUSION", "provider": "ORBIT_CORE", "modalities": ["TEXT", "IMAGE", "TIMELINE", "STRUCTURED", "CONSENT"], "enabled": True},
            {"model_name": "GroundedMultimodalCopilot", "version": "v4.0", "model_type": "COPILOT", "provider": "ORBIT_GROUNDED", "modalities": ["TEXT", "CITATIONS"], "enabled": True},
            {"model_name": "PredictiveRiskEngine", "version": "v1.0-ensemble", "model_type": "PREDICTIVE", "provider": "sklearn", "modalities": ["TABULAR"], "enabled": True},
            {"model_name": "LabTrendAnalyzer", "version": "v2.0", "model_type": "TIME_SERIES", "provider": "OLS_STATISTICAL", "modalities": ["LAB"], "enabled": True},
            {"model_name": "CareGapDetector", "version": "v1.5", "model_type": "CLINICAL_RULES", "provider": "ORBIT_CORE", "modalities": ["STRUCTURED"], "enabled": True},
            {"model_name": "MedicalNLPPipeline", "version": "v2.1", "model_type": "NLP", "provider": "spaCy_Hybrid", "modalities": ["TEXT"], "enabled": True},
            {"model_name": "ImageComparator", "version": "v1.0-demo", "model_type": "VISION_RESEARCH", "provider": "OpenCV_SSIM", "modalities": ["IMAGE"], "enabled": True},
        ]
    }


# ---------------------------------------------------------------------------
# Simulator Endpoints
# ---------------------------------------------------------------------------

@router.post("/simulator/scenario", summary="Execute dynamic scenario simulation through live AI")
def simulate_scenario(body: ScenarioRequest) -> Any:
    return ScenarioSimulatorService.run_scenario(body.scenario_type)


@router.post("/simulator/what-if", summary="Run interactive What-If perturbation analysis")
def simulate_what_if(body: WhatIfRequest) -> Any:
    return ScenarioSimulatorService.run_what_if(
        base_scenario=body.base_scenario,
        add_procedure=body.add_procedure,
        add_consent=body.add_consent,
        set_image_state=body.set_image_state,
        add_cross_hospital_conflict=body.add_cross_hospital_conflict,
        temporal_gap_days=body.temporal_gap_days,
    )
