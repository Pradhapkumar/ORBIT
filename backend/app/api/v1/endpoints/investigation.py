"""
ORBIT Phase 3 — Investigation, Integrity, Alerts & Report API Endpoints
========================================================================
New REST endpoints for the Phase 3 accountability engine:

  POST   /api/v1/investigation/{case_id}/transition
  POST   /api/v1/investigation/{case_id}/evidence
  GET    /api/v1/investigation/{case_id}/report
  GET    /api/v1/investigation/cases
  GET    /api/v1/integrity/{patient_id}
  GET    /api/v1/alerts
  POST   /api/v1/alerts/{alert_id}/read
  GET    /api/v1/alerts/summary
  GET    /api/v1/audit/verify-chain
"""
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, Query, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.api.deps import get_current_user
from backend.app.models.user import User
from backend.app.models.future import AnomalyCase, EvidenceRecord
from backend.app.models.patient import Patient
from backend.app.models.clinical import Encounter, Procedure, DiagnosticReport
from backend.app.models.organ import OrganStatus
from backend.app.models.consent import Consent
from backend.app.models.audit import AuditLog
from backend.app.security.permissions import Permission
from backend.app.security.rbac import require_permission
from backend.app.core.exceptions import NotFoundException
from backend.app.services.investigation_service import InvestigationService
from backend.app.services.ai_service import AIServiceManager
from backend.app.audit.service import AuditService
from backend.app.audit.ledger import AuditLedger
from backend.app.ai.integrity.cross_hospital_checker import CrossHospitalIntegrityEngine
from backend.app.ai.alerts.alert_engine import AlertEngine
from backend.app.ai.reporting.report_generator import RegulatoryReportGenerator

router = APIRouter(tags=["Phase 3: Investigation & Accountability"])


# ---------------------------------------------------------------------------
# Pydantic Schemas
# ---------------------------------------------------------------------------

class CaseTransitionRequest(BaseModel):
    new_status: str
    justification: str
    assignee_id: Optional[str] = None


class AddEvidenceRequest(BaseModel):
    evidence_type: str   # PROCEDURE, REPORT, CONSENT, HOSPITAL_RECORD, STATEMENT
    description: str
    reference_id: Optional[str] = None
    is_supporting: bool = True
    source_node: Optional[str] = None


# ---------------------------------------------------------------------------
# Investigation Case Management
# ---------------------------------------------------------------------------

@router.get("/investigation/cases", summary="List all investigation cases")
def list_cases(
    status: Optional[str] = Query(None),
    risk_category: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)
    cases = InvestigationService.list_cases(
        db=db, status=status, risk_category=risk_category, skip=skip, limit=limit
    )
    return {
        "total": len(cases),
        "cases": [_serialize_case(c) for c in cases],
    }


@router.post(
    "/investigation/{case_id}/transition",
    summary="Transition investigation case status",
)
def transition_case(
    case_id: uuid.UUID,
    body: CaseTransitionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    require_permission(Permission.WRITE_REGULATORY)(current_user)
    try:
        assignee = uuid.UUID(body.assignee_id) if body.assignee_id else None
        case = InvestigationService.transition_case(
            db=db,
            case_id=case_id,
            new_status=body.new_status,
            justification=body.justification,
            actor_user=current_user,
            assignee_id=assignee,
        )
        return {"success": True, "case": _serialize_case(case)}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(e))


@router.post(
    "/investigation/{case_id}/evidence",
    summary="Add evidence record to investigation case",
    status_code=status.HTTP_201_CREATED,
)
def add_evidence(
    case_id: uuid.UUID,
    body: AddEvidenceRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    require_permission(Permission.WRITE_REGULATORY)(current_user)
    try:
        rec = InvestigationService.add_evidence_record(
            db=db,
            case_id=case_id,
            evidence_type=body.evidence_type,
            description=body.description,
            actor_user=current_user,
            reference_id=body.reference_id,
            is_supporting=body.is_supporting,
            source_node=body.source_node,
        )
        return {
            "success": True,
            "evidence_record": {
                "id": str(rec.id),
                "evidence_type": rec.evidence_type,
                "description": rec.description,
                "is_supporting": rec.is_supporting,
                "created_at": rec.created_at.isoformat() if rec.created_at else None,
            },
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get(
    "/investigation/{case_id}/report",
    summary="Generate full regulatory investigation report",
)
def get_investigation_report(
    case_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)

    case = db.query(AnomalyCase).filter(AnomalyCase.id == case_id).first()
    if not case:
        raise NotFoundException("AnomalyCase", case_id)

    patient = case.patient
    if not patient:
        raise NotFoundException("Patient", case.patient_id)

    # Fetch clinical data for integrity check & AI analysis
    organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
    procedures = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
    reports = db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == patient.id).all()
    consents = db.query(Consent).filter(Consent.patient_id == patient.id).all()
    encounters = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()
    audit_logs = db.query(AuditLog).filter(AuditLog.patient_id == patient.id).order_by(
        AuditLog.created_at.desc()
    ).limit(20).all()

    # Build AI analysis
    try:
        ai_analysis = AIServiceManager.analyze_patient(db, str(patient.patient_id), current_user)
    except Exception:
        ai_analysis = {
            "classification": case.risk_category,
            "risk_score": case.risk_score,
            "risk_category": case.risk_category,
            "reasons": case.reasons or [],
            "contributing_factors": [],
            "evidence": [],
            "missing_evidence": [],
            "recommendation": "Requires manual review.",
            "ml_anomaly_score": 0.0,
            "model_provenance": {},
            "organ": case.organ,
            "current_status": case.current_status,
            "previous_status": case.previous_status,
        }

    # Cross-hospital integrity
    o_list = [{"organ": o.organ, "status": o.status, "event_date": o.event_date.strftime("%Y-%m-%d"), "hospital_code": o.hospital.code if o.hospital else "HOSP"} for o in organ_records]
    proc_list = [{"code": p.code, "description": p.description, "date": p.procedure_date.strftime("%Y-%m-%d")} for p in procedures]
    enc_list = [{"start_date": e.start_date.strftime("%Y-%m-%d"), "end_date": (e.end_date.strftime("%Y-%m-%d") if e.end_date else e.start_date.strftime("%Y-%m-%d")), "hospital_code": e.hospital.code if e.hospital else "HOSP"} for e in encounters]
    c_list = [{"purpose": c.purpose, "status": c.status, "granted_at": c.granted_at.strftime("%Y-%m-%d") if c.granted_at else "", "expires_at": c.expires_at.strftime("%Y-%m-%d") if c.expires_at else ""} for c in consents]

    integrity = CrossHospitalIntegrityEngine.full_integrity_check(
        patient_data={"patient_id": patient.patient_id},
        organ_events=o_list,
        encounters=enc_list,
        procedures=proc_list,
        consents=c_list,
    )

    ev_records = [
        {"evidence_type": e.evidence_type, "description": e.description, "is_supporting": e.is_supporting, "reference_id": e.reference_id, "source_node": e.source_node, "created_at": e.created_at.isoformat() if e.created_at else ""}
        for e in case.evidence_records
    ]

    audit_trail = [
        {"action": a.action, "actor_username": a.actor_user.username if a.actor_user else "SYSTEM", "actor_role": a.actor_user.role.name if a.actor_user and a.actor_user.role else "SYSTEM", "reason": a.reason or "", "created_at": a.created_at.isoformat() if a.created_at else ""}
        for a in audit_logs
    ]

    case_dict = _serialize_case(case)
    patient_dict = {"patient_id": patient.patient_id, "full_name": patient.full_name, "date_of_birth": str(patient.date_of_birth) if patient.date_of_birth else ""}

    report = RegulatoryReportGenerator.generate_case_report(
        case=case_dict,
        patient=patient_dict,
        ai_analysis=ai_analysis,
        integrity_check=integrity,
        evidence_records=ev_records,
        audit_trail=audit_trail,
        reviewing_officer=current_user.full_name,
    )

    # Audit log the report generation
    AuditLedger.append(
        db=db,
        action="REGULATORY_REPORT_GENERATED",
        entity_type="AnomalyCase",
        entity_id=str(case_id),
        actor_user_id=current_user.id,
        patient_id=patient.id,
        hospital_id=current_user.hospital_id,
        reason=f"Regulatory report generated for case {case_id}",
    )

    return report


# ---------------------------------------------------------------------------
# Cross-Hospital Integrity
# ---------------------------------------------------------------------------

@router.get(
    "/integrity/{patient_id}",
    summary="Run cross-hospital integrity check for a patient",
)
def get_integrity_check(
    patient_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)

    # Resolve patient
    patient = (
        db.query(Patient).filter(Patient.patient_id == patient_id).first()
        or db.query(Patient).filter(Patient.id == patient_id).first()
    )
    if not patient:
        raise NotFoundException("Patient", patient_id)

    organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
    procedures = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
    consents = db.query(Consent).filter(Consent.patient_id == patient.id).all()
    encounters = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()

    o_list = [{"organ": o.organ, "status": o.status, "event_date": o.event_date.strftime("%Y-%m-%d"), "hospital_code": o.hospital.code if o.hospital else "HOSP"} for o in organ_records]
    proc_list = [{"code": p.code, "description": p.description, "date": p.procedure_date.strftime("%Y-%m-%d")} for p in procedures]
    enc_list = [{"start_date": e.start_date.strftime("%Y-%m-%d"), "end_date": (e.end_date.strftime("%Y-%m-%d") if e.end_date else e.start_date.strftime("%Y-%m-%d")), "hospital_code": e.hospital.code if e.hospital else "HOSP"} for e in encounters]
    c_list = [{"purpose": c.purpose, "status": c.status, "granted_at": c.granted_at.strftime("%Y-%m-%d") if c.granted_at else "", "expires_at": c.expires_at.strftime("%Y-%m-%d") if c.expires_at else ""} for c in consents]

    result = CrossHospitalIntegrityEngine.full_integrity_check(
        patient_data={"patient_id": patient.patient_id},
        organ_events=o_list,
        encounters=enc_list,
        procedures=proc_list,
        consents=c_list,
    )

    AuditLedger.append(
        db=db,
        action="INTEGRITY_CHECK_EXECUTED",
        entity_type="Patient",
        entity_id=str(patient.id),
        actor_user_id=current_user.id,
        patient_id=patient.id,
        hospital_id=current_user.hospital_id,
        reason=f"Cross-hospital integrity check: {result['overall_integrity']}",
    )
    return result


# ---------------------------------------------------------------------------
# Alert System
# ---------------------------------------------------------------------------

@router.get("/alerts", summary="Get real-time clinical & system alerts")
def get_alerts(
    severity: Optional[str] = Query(None),
    alert_type: Optional[str] = Query(None),
    unread_only: bool = Query(False),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)
    AlertEngine.seed_demo_alerts()
    alerts = AlertEngine.get_alerts(
        severity=severity,
        alert_type=alert_type,
        unread_only=unread_only,
        limit=limit,
    )
    return {"total": len(alerts), "alerts": alerts}


@router.get("/alerts/summary", summary="Get alert count summary")
def get_alert_summary(
    current_user: User = Depends(get_current_user),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)
    AlertEngine.seed_demo_alerts()
    return AlertEngine.get_summary()


@router.post("/alerts/{alert_id}/read", summary="Mark alert as read")
def mark_alert_read(
    alert_id: str,
    current_user: User = Depends(get_current_user),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)
    success = AlertEngine.mark_read(alert_id)
    return {"success": success}


# ---------------------------------------------------------------------------
# Audit Chain Verification
# ---------------------------------------------------------------------------

@router.get("/audit/verify-chain", summary="Verify audit ledger hash chain integrity")
def verify_audit_chain(
    limit: int = Query(500, ge=1, le=2000),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Any:
    require_permission(Permission.READ_REGULATORY)(current_user)
    result = AuditLedger.verify_chain(db=db, limit=limit)
    if result.get("broken_links"):
        AlertEngine.alert_audit_chain_compromised(result["broken_links"])
    return result


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _serialize_case(case: AnomalyCase) -> Dict[str, Any]:
    return {
        "id": str(case.id),
        "patient_id": str(case.patient_id),
        "patient_identifier": case.patient.patient_id if case.patient else None,
        "patient_name": case.patient.full_name if case.patient else None,
        "organ": case.organ,
        "current_status": case.current_status,
        "previous_status": case.previous_status,
        "risk_score": case.risk_score,
        "risk_category": case.risk_category,
        "reasons": case.reasons or [],
        "status": case.status,
        "assigned_to_username": case.assigned_to.username if case.assigned_to else None,
        "created_at": case.created_at.isoformat() if case.created_at else None,
        "evidence_records": [
            {
                "id": str(e.id),
                "evidence_type": e.evidence_type,
                "description": e.description,
                "is_supporting": e.is_supporting,
                "reference_id": e.reference_id,
                "source_node": e.source_node,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in (case.evidence_records or [])
        ],
    }
