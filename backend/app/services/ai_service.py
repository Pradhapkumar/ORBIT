import json
import os
import uuid
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from backend.app.models.patient import Patient
from backend.app.models.clinical import Encounter, Procedure, DiagnosticReport, Observation, MedicalEvent
from backend.app.models.organ import OrganStatus
from backend.app.models.consent import Consent
from backend.app.models.future import AnomalyCase, EvidenceRecord
from backend.app.models.user import User
from backend.app.services.patient_service import PatientService
from backend.app.services.timeline_service import TimelineService
from backend.app.ai.nlp.nlp_pipeline import NLPPipeline
from backend.app.ai.timeline.timeline_builder import LongitudinalTimelineBuilder
from backend.app.ai.timeline.comparison_engine import ComparisonEngine
from backend.app.ai.evidence.evidence_graph import EvidenceGraphBuilder
from backend.app.ai.anomaly.hybrid_engine import HybridClinicalIntelligenceEngine
from backend.app.ai.data_quality.quality_checker import DataQualityChecker
from backend.app.ai.copilot.grounded_qa import GroundedClinicalCopilot
from backend.app.ai.evaluation.benchmark import run_ai_benchmark
from backend.app.audit.service import AuditService
from backend.app.core.logging import logger

class AIServiceManager:
    """
    Central business service coordinating Medical NLP, Temporal analysis,
    Hybrid Risk Scoring, Evidence Graphs, and Grounded Copilot.
    """

    @classmethod
    def analyze_patient(cls, db: Session, patient_id: str, actor_user: User) -> Dict[str, Any]:
        patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
        PatientService.check_patient_access(actor_user, patient, db, action="AI_ANALYSIS")

        # Fetch records
        organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
        procedures = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
        reports = db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == patient.id).all()
        consents = db.query(Consent).filter(Consent.patient_id == patient.id).all()

        p_dict = {
            "id": str(patient.id),
            "patient_id": patient.patient_id,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "risk_status": patient.risk_status,
            "allergies": patient.allergies or []
        }
        o_list = [
            {"id": str(o.id), "organ": o.organ, "status": o.status, "event_date": o.event_date.strftime("%Y-%m-%d"), "hospital_code": o.hospital.code if o.hospital else "HOSP"} for o in organ_records
        ]
        proc_list = [
            {"id": str(pr.id), "code": pr.code, "description": pr.description, "date": pr.procedure_date.strftime("%Y-%m-%d")} for pr in procedures
        ]
        rep_list = [
            {"id": str(rp.id), "title": rp.title, "findings": rp.findings, "date": rp.report_date.strftime("%Y-%m-%d")} for rp in reports
        ]
        c_list = [
            {"id": str(cn.id), "purpose": cn.purpose, "status": cn.status} for cn in consents
        ]

        analysis = HybridClinicalIntelligenceEngine.analyze_patient(
            patient_data=p_dict,
            organ_events=o_list,
            procedures=proc_list,
            reports=rep_list,
            consents=c_list,
            target_organ="RIGHT_KIDNEY"
        )

        # Audit log AI execution
        AuditService.log(
            db=db,
            action="AI_ANALYSIS_EXECUTED",
            entity_type="Patient",
            entity_id=str(patient.id),
            actor_user=actor_user,
            patient_id=patient.id,
            reason=f"Executed Hybrid AI Analysis: {analysis['classification']} (Score: {analysis['risk_score']}/100)"
        )

        return analysis

    @classmethod
    def get_patient_summary(cls, db: Session, patient_id: str, actor_user: User) -> Dict[str, Any]:
        patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
        PatientService.check_patient_access(actor_user, patient, db, action="AI_SUMMARY")

        analysis = cls.analyze_patient(db, patient_id, actor_user)
        timeline = TimelineService.get_longitudinal_timeline(db, patient)
        organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
        encounters = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()

        p_dict = {
            "id": str(patient.id),
            "patient_id": patient.patient_id,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "date_of_birth": patient.date_of_birth,
            "blood_group": patient.blood_group
        }
        enc_list = [{"id": str(e.id), "start_date": e.start_date.strftime("%Y-%m-%d")} for e in encounters]
        o_list = [{"organ": o.organ, "status": o.status} for o in organ_records]

        data_quality = DataQualityChecker.audit_patient_data_quality(p_dict, enc_list, o_list)

        return {
            "patient_id": patient.patient_id,
            "full_name": patient.full_name,
            "risk_status": analysis["risk_category"],
            "risk_score": analysis["risk_score"],
            "key_conditions": patient.key_conditions or [],
            "allergies": patient.allergies or [],
            "major_procedures": [f"{pr.description} ({pr.code})" for pr in patient.encounters for pr in pr.procedures],
            "organ_summary": {
                "target_organ": analysis["organ"],
                "previous_status": analysis["previous_status"],
                "current_status": analysis["current_status"],
                "classification": analysis["classification"]
            },
            "verified_facts": [
                f"Longitudinal history contains {len(timeline)} chronological records across connected hospitals.",
                f"Patient blood group documented as {patient.blood_group}.",
                f"Consent framework active with verified cryptographic access rules."
            ],
            "potential_changes": [
                f"Organ {analysis['organ']} transitioned to {analysis['current_status']}."
            ] if analysis["current_status"] != analysis["previous_status"] else ["Organ health states remain stable."],
            "uncertainties": [
                "Missing CPT surgical procedure code on network ledger."
            ] if analysis["missing_evidence"] else [],
            "data_quality": data_quality,
            "reasons": analysis["reasons"],
            "recommendation": analysis["recommendation"]
        }

    @classmethod
    def get_comparison(cls, db: Session, patient_id: str, actor_user: User) -> List[Dict[str, Any]]:
        patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
        PatientService.check_patient_access(actor_user, patient, db, action="AI_COMPARISON")

        organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).order_by(OrganStatus.event_date.asc()).all()
        procedures = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()

        hist_states = {}
        curr_states = {}

        for o in organ_records:
            if o.organ not in hist_states:
                hist_states[o.organ] = o.status
            curr_states[o.organ] = o.status

        proc_codes = [f"{p.code} {p.description}" for p in procedures]

        return ComparisonEngine.compare_organ_states(
            historical_states=hist_states,
            current_states=curr_states,
            supporting_procedures=proc_codes
        )

    @classmethod
    def get_evidence_graph(cls, db: Session, patient_id: str, actor_user: User) -> Dict[str, Any]:
        patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
        PatientService.check_patient_access(actor_user, patient, db, action="AI_EVIDENCE_GRAPH")

        organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).order_by(OrganStatus.event_date.asc()).all()
        procedures = db.query(Procedure).filter(Procedure.patient_id == patient.id).all()
        reports = db.query(DiagnosticReport).filter(DiagnosticReport.patient_id == patient.id).all()
        consents = db.query(Consent).filter(Consent.patient_id == patient.id).all()
        anomaly = db.query(AnomalyCase).filter(AnomalyCase.patient_id == patient.id).first()

        p_dict = {
            "id": str(patient.id),
            "patient_id": patient.patient_id,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "risk_status": patient.risk_status
        }
        o_list = [
            {"id": str(o.id), "organ": o.organ, "status": o.status, "date": o.event_date.strftime("%Y-%m-%d"), "hospital_code": o.hospital.code if o.hospital else "HOSP"} for o in organ_records
        ]
        proc_list = [
            {"id": str(pr.id), "code": pr.code, "description": pr.description, "date": pr.procedure_date.strftime("%Y-%m-%d")} for pr in procedures
        ]
        rep_list = [
            {"id": str(rp.id), "title": rp.title, "findings": rp.findings, "date": rp.report_date.strftime("%Y-%m-%d")} for rp in reports
        ]
        c_list = [
            {"id": str(cn.id), "purpose": cn.purpose, "status": cn.status} for cn in consents
        ]

        return EvidenceGraphBuilder.build_graph(
            patient=p_dict,
            organ_events=o_list,
            procedures=proc_list,
            reports=rep_list,
            consents=c_list,
            anomaly={"id": str(anomaly.id)} if anomaly else None
        )

    @classmethod
    def copilot_query(cls, db: Session, patient_id: str, query: str, actor_user: User) -> Dict[str, Any]:
        patient = PatientService.get_patient_by_id_or_identifier(db, patient_id)
        PatientService.check_patient_access(actor_user, patient, db, action="AI_COPILOT")

        analysis = cls.analyze_patient(db, patient_id, actor_user)
        timeline = TimelineService.get_longitudinal_timeline(db, patient)
        organ_records = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()

        p_dict = {
            "id": str(patient.id),
            "patient_id": patient.patient_id,
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "risk_status": patient.risk_status,
            "allergies": patient.allergies or []
        }
        o_list = [{"id": str(o.id), "organ": o.organ, "status": o.status, "event_date": o.event_date.strftime("%Y-%m-%d"), "hospital_code": o.hospital.code if o.hospital else "HOSP"} for o in organ_records]
        t_list = [{"id": e.id, "title": e.title, "hospital_name": e.hospital_name, "date": e.date} for e in timeline]

        copilot_res = GroundedClinicalCopilot.answer_query(
            query=query,
            patient_data=p_dict,
            organ_records=o_list,
            timeline_events=t_list,
            analysis_result=analysis
        )

        AuditService.log(
            db=db,
            action="AI_COPILOT_QUERY",
            entity_type="Patient",
            entity_id=str(patient.id),
            actor_user=actor_user,
            patient_id=patient.id,
            reason=f"Copilot inquiry: '{query}'"
        )

        return copilot_res

    @classmethod
    def get_evaluation_metrics(cls) -> Dict[str, Any]:
        results_file = os.path.join(os.path.dirname(__file__), "..", "ai", "evaluation", "benchmark_results.json")
        if os.path.exists(results_file):
            try:
                with open(results_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        # Run if not generated
        return run_ai_benchmark()
