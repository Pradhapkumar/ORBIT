import uuid
from typing import List
from sqlalchemy.orm import Session
from backend.app.models.hospital import Hospital
from backend.app.schemas.hospital import HospitalCreate
from backend.app.core.exceptions import NotFoundException

class HospitalService:
    @staticmethod
    def get_hospitals(db: Session, skip: int = 0, limit: int = 100) -> List[Hospital]:
        return db.query(Hospital).filter(Hospital.is_active == True).offset(skip).limit(limit).all()

    @staticmethod
    def get_hospital_by_id(db: Session, hospital_id: uuid.UUID) -> Hospital:
        hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
        if not hospital:
            raise NotFoundException("Hospital", hospital_id)
        return hospital

    @staticmethod
    def create_hospital(db: Session, hospital_in: HospitalCreate) -> Hospital:
        hosp = Hospital(
            code=hospital_in.code,
            name=hospital_in.name,
            location=hospital_in.location,
            address=hospital_in.address,
            contact_email=hospital_in.contact_email,
            phone=hospital_in.phone,
            facility_type=hospital_in.facility_type
        )
        db.add(hosp)
        db.commit()
        db.refresh(hosp)
        return hosp
