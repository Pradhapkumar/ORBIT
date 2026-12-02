from fastapi import APIRouter
from backend.app.api.v1.endpoints import (
    auth,
    patients,
    encounters,
    medical_events,
    organ_status,
    hospitals,
    consents,
    audit,
    regulatory,
    ai,
    investigation,
    phase4
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(patients.router)
api_router.include_router(encounters.router)
api_router.include_router(medical_events.router)
api_router.include_router(organ_status.router)
api_router.include_router(hospitals.router)
api_router.include_router(consents.router)
api_router.include_router(audit.router)
api_router.include_router(regulatory.router)
api_router.include_router(ai.router)
api_router.include_router(investigation.router)
api_router.include_router(phase4.router)
