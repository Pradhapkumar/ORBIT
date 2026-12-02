import uuid
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.app.models.patient import Patient
from backend.app.models.clinical import Encounter, Procedure, DiagnosticReport, Observation, Diagnosis, Medication, MedicalEvent
from backend.app.models.organ import OrganStatus
from backend.app.schemas.clinical import TimelineEventOut, MedicalEventCreate
from backend.app.models.user import User
from backend.app.audit.service import AuditService

class TimelineService:
    @staticmethod
    def get_longitudinal_timeline(db: Session, patient: Patient) -> List[TimelineEventOut]:
        """
        Compiles a comprehensive, chronologically sorted longitudinal medical timeline 
        aggregating encounters, procedures, imaging reports, observations, diagnoses, 
        and organ status records across all connected hospitals.
        """
        events: List[TimelineEventOut] = []

        # 1. Encounters
        encounters = db.query(Encounter).filter(Encounter.patient_id == patient.id).all()
        for enc in encounters:
            hosp_name = enc.hospital.name if enc.hospital else "Unknown Hospital"
            hosp_code = enc.hospital.code if enc.hospital else "HOSP-UNK"
            
            events.append(TimelineEventOut(
                id=f"enc-{enc.id}",
                type="VISIT",
                date=enc.start_date.strftime("%Y-%m-%d"),
                title=f"Encounter: {enc.encounter_type}",
                description=f"Visited {hosp_name}. Reason: {enc.reason or 'Routine Consultation'}",
                hospital_name=hosp_name,
                hospital_code=hosp_code,
                reference_id=f"ENC-{str(enc.id)[:8]}",
                details={
                    "encounter_type": enc.encounter_type,
                    "reason": enc.reason,
                    "status": enc.status
                }
            ))

            # Diagnoses linked to encounter
            for dx in enc.diagnoses:
                events.append(TimelineEventOut(
                    id=f"dx-{dx.id}",
                    type="DIAGNOSIS",
                    date=dx.diagnosed_date.strftime("%Y-%m-%d"),
                    title=f"Diagnosis: {dx.description}",
                    description=f"ICD-10 Code [{dx.code}] — Status: {dx.status}",
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    reference_id=f"DX-{str(dx.id)[:8]}",
                    details={"code": dx.code, "description": dx.description, "status": dx.status}
                ))

            # Medications linked to encounter
            for med in enc.medications:
                events.append(TimelineEventOut(
                    id=f"med-{med.id}",
                    type="MEDICATION",
                    date=med.start_date.strftime("%Y-%m-%d"),
                    title=f"Prescription: {med.name} ({med.dosage})",
                    description=f"Sig: {med.frequency} ({med.route}) — Status: {med.status}",
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    reference_id=f"MED-{str(med.id)[:8]}",
                    details={"name": med.name, "dosage": med.dosage, "frequency": med.frequency, "status": med.status}
                ))

            # Observations linked to encounter
            for obs in enc.observations:
                val = f"{obs.value_numeric} {obs.unit or ''}" if obs.value_numeric is not None else (obs.value_text or "")
                events.append(TimelineEventOut(
                    id=f"obs-{obs.id}",
                    type="LAB",
                    date=obs.observed_date.strftime("%Y-%m-%d"),
                    title=f"Observation: {obs.description}",
                    description=f"Result: {val} (Category: {obs.category})",
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    reference_id=f"OBS-{str(obs.id)[:8]}",
                    details={"code": obs.code, "description": obs.description, "value": val, "category": obs.category}
                ))

            # Diagnostic Reports linked to encounter
            for rep in enc.diagnostic_reports:
                events.append(TimelineEventOut(
                    id=f"rep-{rep.id}",
                    type="IMAGING",
                    date=rep.report_date.strftime("%Y-%m-%d"),
                    title=f"{rep.category} Scan: {rep.title}",
                    description=f"Findings: {rep.findings}",
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    reference_id=f"REP-{str(rep.id)[:8]}",
                    details={"title": rep.title, "findings": rep.findings, "conclusion": rep.conclusion}
                ))

            # Procedures linked to encounter
            for proc in enc.procedures:
                events.append(TimelineEventOut(
                    id=f"proc-{proc.id}",
                    type="PROCEDURE",
                    date=proc.procedure_date.strftime("%Y-%m-%d"),
                    title=f"Procedure: {proc.description}",
                    description=f"CPT Code [{proc.code}] — Status: {proc.status}",
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    reference_id=f"PRC-{str(proc.id)[:8]}",
                    details={"code": proc.code, "description": proc.description, "status": proc.status, "notes": proc.notes}
                ))

        # 2. Standalone Organ Status Events
        organ_statuses = db.query(OrganStatus).filter(OrganStatus.patient_id == patient.id).all()
        for org in organ_statuses:
            hosp_name = org.hospital.name if org.hospital else "Ledger Node"
            hosp_code = org.hospital.code if org.hospital else "LEDGER"
            
            events.append(TimelineEventOut(
                id=f"org-{org.id}",
                type="ORGAN_STATUS",
                date=org.event_date.strftime("%Y-%m-%d"),
                title=f"Organ Trace: {org.organ.replace('_', ' ').title()}",
                description=f"Status recorded as '{org.status}'. Confidence: {int((org.confidence or 1.0) * 100)}%",
                hospital_name=hosp_name,
                hospital_code=hosp_code,
                reference_id=f"ORG-{str(org.id)[:8]}",
                details={"organ": org.organ, "status": org.status, "notes": org.notes}
            ))

        # 3. Explicit MedicalEvents table entries
        med_events = db.query(MedicalEvent).filter(MedicalEvent.patient_id == patient.id).all()
        for me in med_events:
            # Check if not duplicated by id
            if not any(e.id == f"me-{me.id}" for e in events):
                hosp_name = me.hospital.name if me.hospital else "Network Node"
                hosp_code = me.hospital.code if me.hospital else "HOSP-UNK"
                events.append(TimelineEventOut(
                    id=f"me-{me.id}",
                    type=me.event_type,
                    date=me.event_date.strftime("%Y-%m-%d"),
                    title=me.title,
                    description=me.description,
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    reference_id=me.source_record_id or f"EVT-{str(me.id)[:8]}",
                    details=me.metadata_json
                ))

        # Sort chronologically ascending
        events.sort(key=lambda x: x.date)
        return events

    @staticmethod
    def create_medical_event(db: Session, event_in: MedicalEventCreate, actor_user: User) -> MedicalEvent:
        event = MedicalEvent(
            patient_id=event_in.patient_id,
            hospital_id=event_in.hospital_id,
            event_type=event_in.event_type,
            event_date=event_in.event_date,
            title=event_in.title,
            description=event_in.description,
            source=event_in.source,
            source_record_id=event_in.source_record_id,
            created_by_user_id=actor_user.id,
            metadata_json=event_in.metadata_json
        )
        db.add(event)
        db.commit()
        db.refresh(event)

        AuditService.log(
            db=db,
            action="MEDICAL_RECORD_CREATED",
            entity_type="MedicalEvent",
            entity_id=str(event.id),
            actor_user=actor_user,
            patient_id=event_in.patient_id,
            hospital_id=event_in.hospital_id,
            reason=f"Created {event.event_type} medical event '{event.title}'"
        )
        return event
