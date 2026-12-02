import uuid
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends, Query, Body, HTTPException, status
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.services.ai_service import AIServiceManager
from backend.app.services.patient_service import PatientService
from backend.app.ai.nlp.nlp_pipeline import NLPPipeline
from backend.app.models.user import User
from backend.app.models.future import AnomalyCase
from backend.app.api.deps import get_current_user
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission, require_role
from backend.app.audit.service import AuditService
from pydantic import BaseModel

router = APIRouter(prefix="/ai", tags=["AI Clinical Intelligence Engine"])

class CopilotQueryRequest(BaseModel):
    patient_id: str
    query: str

class DocumentAnalyzeRequest(BaseModel):
    document_text: str
    document_title: Optional[str] = "Synthetic Document"

class AnomalyReviewRequest(BaseModel):
    status: str # ACKNOWLEDGE, REQUEST_EVIDENCE, MARK_EXPLAINED, ESCALATE, CLOSED
    justification: str

@router.post("/analyze-patient/{patient_id}")
def analyze_patient_ai(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AIServiceManager.analyze_patient(db, patient_id, current_user)

@router.get("/patient/{patient_id}/summary")
def get_patient_ai_summary(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AIServiceManager.get_patient_summary(db, patient_id, current_user)

@router.get("/patient/{patient_id}/comparison")
def get_patient_ai_comparison(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AIServiceManager.get_comparison(db, patient_id, current_user)

@router.get("/patient/{patient_id}/evidence-graph")
def get_patient_evidence_graph(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AIServiceManager.get_evidence_graph(db, patient_id, current_user)

@router.post("/copilot/query")
def query_clinical_copilot(
    request_in: CopilotQueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return AIServiceManager.copilot_query(
        db=db,
        patient_id=request_in.patient_id,
        query=request_in.query,
        actor_user=current_user
    )

@router.post("/documents/analyze")
def analyze_document_text(
    request_in: DocumentAnalyzeRequest,
    current_user: User = Depends(get_current_user)
):
    return NLPPipeline.process_text(request_in.document_text)

@router.get("/evaluation/metrics")
def get_ai_evaluation_metrics():
    """Returns actual measured benchmark metrics (Precision, Recall, F1, FPR, Confusion Matrix)."""
    return AIServiceManager.get_evaluation_metrics()

@router.post("/anomalies/{case_id}/review")
def review_anomaly_case(
    case_id: uuid.UUID,
    review_in: AnomalyReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    require_role(["REGULATOR", "SYSTEM_ADMIN"])(current_user)

    case = db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Anomaly case not found")

    old_status = case.status
    case.status = review_in.status
    case.assigned_to_user_id = current_user.id
    db.commit()

    AuditService.log(
        db=db,
        action="ANOMALY_CASE_REVIEWED",
        entity_type="AnomalyCase",
        entity_id=str(case.id),
        actor_user=current_user,
        patient_id=case.patient_id,
        new_value={"old_status": old_status, "new_status": review_in.status, "justification": review_in.justification},
        reason=f"Regulatory officer updated case status to {review_in.status}: {review_in.justification}"
    )

    return {
        "case_id": str(case.id),
        "status": case.status,
        "reviewed_by": current_user.username,
        "justification": review_in.justification
    }
