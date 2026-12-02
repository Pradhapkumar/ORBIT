import uuid
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from backend.app.models.audit import AuditLog
from backend.app.models.user import User
from backend.app.core.logging import logger

class AuditService:
    @staticmethod
    def log(
        db: Session,
        action: str,
        entity_type: str,
        entity_id: Optional[str] = None,
        actor_user: Optional[User] = None,
        patient_id: Optional[uuid.UUID] = None,
        hospital_id: Optional[uuid.UUID] = None,
        old_value: Optional[Dict[str, Any]] = None,
        new_value: Optional[Dict[str, Any]] = None,
        reason: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None
    ) -> AuditLog:
        """
        Append an immutable audit entry to the audit_logs table.
        """
        actor_id = actor_user.id if actor_user else None
        hosp_id = hospital_id or (actor_user.hospital_id if actor_user else None)

        audit_entry = AuditLog(
            actor_user_id=actor_id,
            hospital_id=hosp_id,
            patient_id=patient_id,
            action=action,
            entity_type=entity_type,
            entity_id=str(entity_id) if entity_id else None,
            old_value=old_value,
            new_value=new_value,
            reason=reason,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.add(audit_entry)
        db.commit()
        db.refresh(audit_entry)
        
        logger.info(f"AUDIT: [{action}] by User={actor_id} on Entity={entity_type}:{entity_id} - Reason: {reason}")
        return audit_entry

    @staticmethod
    def get_logs(
        db: Session,
        patient_id: Optional[uuid.UUID] = None,
        actor_user_id: Optional[uuid.UUID] = None,
        action: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[AuditLog]:
        query = db.query(AuditLog)
        if patient_id:
            query = query.filter(AuditLog.patient_id == patient_id)
        if actor_user_id:
            query = query.filter(AuditLog.actor_user_id == actor_user_id)
        if action:
            query = query.filter(AuditLog.action == action)
        
        return query.order_by(AuditLog.created_at.desc()).offset(skip).limit(limit).all()
