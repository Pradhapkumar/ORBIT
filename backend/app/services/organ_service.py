import uuid
from typing import List, Dict, Any
from sqlalchemy.orm import Session
from backend.app.models.patient import Patient
from backend.app.models.organ import OrganStatus
from backend.app.models.user import User
from backend.app.schemas.organ import OrganCardOut, OrganHistoryItem, OrganStatusCreate
from backend.app.audit.service import AuditService

TRACKED_ORGANS = [
    "RIGHT_KIDNEY",
    "LEFT_KIDNEY",
    "LIVER",
    "HEART",
    "RIGHT_LUNG",
    "LEFT_LUNG",
    "PANCREAS"
]

class OrganService:
    @staticmethod
    def get_patient_organ_cards(db: Session, patient: Patient) -> List[OrganCardOut]:
        """
        Builds presentation cards for all major tracked organs, including latest status,
        last verification date, reporting hospital, and historical state transitions.
        """
        cards: List[OrganCardOut] = []

        for organ_name in TRACKED_ORGANS:
            records = db.query(OrganStatus).filter(
                OrganStatus.patient_id == patient.id,
                OrganStatus.organ == organ_name
            ).order_by(OrganStatus.event_date.asc()).all()

            history_items: List[OrganHistoryItem] = []
            for r in records:
                hosp_name = r.hospital.name if r.hospital else "Hospital Ledger"
                hosp_code = r.hospital.code if r.hospital else "LEDGER"
                
                src_desc = "Clinical Examination"
                if r.source_report:
                    src_desc = f"{r.source_report.category} Scan: {r.source_report.title}"
                elif r.verified_procedure:
                    src_desc = f"Procedure [{r.verified_procedure.code}]: {r.verified_procedure.description}"
                elif r.evidence_record:
                    src_desc = r.evidence_record.description

                history_items.append(OrganHistoryItem(
                    id=r.id,
                    status=r.status,
                    event_date=r.event_date.strftime("%Y-%m-%d"),
                    hospital_name=hosp_name,
                    hospital_code=hosp_code,
                    source_description=src_desc,
                    confidence=r.confidence,
                    notes=r.notes
                ))

            if records:
                latest = records[-1]
                current_status = latest.status
                last_date = latest.event_date.strftime("%Y-%m-%d")
                last_hosp = latest.hospital.name if latest.hospital else None
                last_code = latest.hospital.code if latest.hospital else None
            else:
                current_status = "UNKNOWN"
                last_date = None
                last_hosp = None
                last_code = None

            cards.append(OrganCardOut(
                organ=organ_name,
                current_status=current_status,
                last_verified_date=last_date,
                last_hospital_name=last_hosp,
                last_hospital_code=last_code,
                history=history_items
            ))

        return cards

    @staticmethod
    def create_organ_status(db: Session, organ_in: OrganStatusCreate, actor_user: User) -> OrganStatus:
        status_rec = OrganStatus(
            patient_id=organ_in.patient_id,
            hospital_id=organ_in.hospital_id,
            organ=organ_in.organ,
            status=organ_in.status,
            event_date=organ_in.event_date,
            confidence=organ_in.confidence,
            notes=organ_in.notes,
            evidence_record_id=organ_in.evidence_record_id,
            source_report_id=organ_in.source_report_id,
            verified_procedure_id=organ_in.verified_procedure_id,
            recorded_by_user_id=actor_user.id
        )
        db.add(status_rec)
        db.commit()
        db.refresh(status_rec)

        AuditService.log(
            db=db,
            action="ORGAN_STATUS_CREATED",
            entity_type="OrganStatus",
            entity_id=str(status_rec.id),
            actor_user=actor_user,
            patient_id=organ_in.patient_id,
            hospital_id=organ_in.hospital_id,
            new_value={"organ": status_rec.organ, "status": status_rec.status},
            reason=f"Recorded organ status '{status_rec.status}' for {status_rec.organ}"
        )
        return status_rec
