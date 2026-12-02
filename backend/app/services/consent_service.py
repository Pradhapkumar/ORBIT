import datetime
import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from backend.app.models.consent import Consent, ConsentEvent
from backend.app.models.user import User
from backend.app.schemas.consent import ConsentCreate, ConsentOut
from backend.app.core.exceptions import NotFoundException, ForbiddenException
from backend.app.audit.service import AuditService

class ConsentService:
    @staticmethod
    def create_consent(db: Session, consent_in: ConsentCreate, actor_user: User) -> Consent:
        now = datetime.datetime.now(datetime.timezone.utc)
        expires_at = now + datetime.timedelta(days=consent_in.expires_in_days)

        consent = Consent(
            patient_id=consent_in.patient_id,
            requesting_hospital_id=consent_in.requesting_hospital_id,
            granted_to_user_id=actor_user.id if actor_user.role_name != "PATIENT" else None,
            requested_scope=consent_in.requested_scope,
            purpose=consent_in.purpose,
            status="GRANTED",
            granted_at=now,
            expires_at=expires_at
        )
        db.add(consent)
        db.commit()
        db.refresh(consent)

        # Log event
        event = ConsentEvent(
            consent_id=consent.id,
            action="GRANTED",
            actor_user_id=actor_user.id,
            notes=f"Granted scope '{consent.requested_scope}' for {consent_in.expires_in_days} days"
        )
        db.add(event)
        db.commit()

        AuditService.log(
            db=db,
            action="CONSENT_GRANTED",
            entity_type="Consent",
            entity_id=str(consent.id),
            actor_user=actor_user,
            patient_id=consent.patient_id,
            hospital_id=consent.requesting_hospital_id,
            new_value={"scope": consent.requested_scope, "status": consent.status},
            reason=f"Patient granted consent to Hospital ID '{consent.requesting_hospital_id}'"
        )
        return consent

    @staticmethod
    def revoke_consent(db: Session, consent_id: uuid.UUID, reason: str, actor_user: User) -> Consent:
        consent = db.query(Consent).filter(Consent.id == consent_id).first()
        if not consent:
            raise NotFoundException("Consent", consent_id)

        # Patient can revoke own consent, or Hospital Admin
        if actor_user.role_name == "PATIENT" and consent.patient.user_id != actor_user.id:
            raise ForbiddenException("Cannot revoke consent belonging to another patient")

        now = datetime.datetime.now(datetime.timezone.utc)
        consent.status = "REVOKED"
        consent.revoked_at = now
        consent.revocation_reason = reason
        db.commit()
        db.refresh(consent)

        event = ConsentEvent(
            consent_id=consent.id,
            action="REVOKED",
            actor_user_id=actor_user.id,
            notes=f"Revoked: {reason}"
        )
        db.add(event)
        db.commit()

        AuditService.log(
            db=db,
            action="CONSENT_REVOKED",
            entity_type="Consent",
            entity_id=str(consent.id),
            actor_user=actor_user,
            patient_id=consent.patient_id,
            hospital_id=consent.requesting_hospital_id,
            new_value={"status": "REVOKED", "reason": reason},
            reason=f"Revoked consent record: {reason}"
        )
        return consent

    @staticmethod
    def list_consents(
        db: Session,
        patient_id: Optional[uuid.UUID] = None,
        hospital_id: Optional[uuid.UUID] = None
    ) -> List[Consent]:
        query = db.query(Consent)
        if patient_id:
            query = query.filter(Consent.patient_id == patient_id)
        if hospital_id:
            query = query.filter(Consent.requesting_hospital_id == hospital_id)
        return query.order_by(Consent.created_at.desc()).all()
