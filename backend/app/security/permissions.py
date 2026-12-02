from enum import Enum
from typing import Set, Dict

class Permission(str, Enum):
    # Patient permissions
    READ_PATIENT = "patient:read"
    WRITE_PATIENT = "patient:write"
    SEARCH_PATIENTS = "patient:search"
    
    # Clinical & Timeline permissions
    READ_CLINICAL = "clinical:read"
    WRITE_CLINICAL = "clinical:write"
    
    # Organ status permissions
    READ_ORGAN_STATUS = "organ_status:read"
    WRITE_ORGAN_STATUS = "organ_status:write"
    
    # Consent permissions
    READ_CONSENT = "consent:read"
    WRITE_CONSENT = "consent:write"
    
    # Audit & Regulatory permissions
    READ_AUDIT = "audit:read"
    READ_REGULATORY = "regulatory:read"
    WRITE_REGULATORY = "regulatory:write"
    
    # Hospital & System admin
    MANAGE_HOSPITAL = "hospital:manage"
    SYSTEM_ADMIN = "system:admin"

ROLE_PERMISSIONS: Dict[str, Set[Permission]] = {
    "PATIENT": {
        Permission.READ_PATIENT,
        Permission.READ_CLINICAL,
        Permission.READ_ORGAN_STATUS,
        Permission.READ_CONSENT,
        Permission.WRITE_CONSENT
    },
    "DOCTOR": {
        Permission.SEARCH_PATIENTS,
        Permission.READ_PATIENT,
        Permission.READ_CLINICAL,
        Permission.WRITE_CLINICAL,
        Permission.READ_ORGAN_STATUS,
        Permission.WRITE_ORGAN_STATUS,
        Permission.READ_CONSENT,
        Permission.READ_AUDIT
    },
    "HOSPITAL_ADMIN": {
        Permission.SEARCH_PATIENTS,
        Permission.READ_PATIENT,
        Permission.READ_CLINICAL,
        Permission.READ_ORGAN_STATUS,
        Permission.MANAGE_HOSPITAL,
        Permission.READ_AUDIT
    },
    "REGULATOR": {
        Permission.READ_REGULATORY,
        Permission.WRITE_REGULATORY,
        Permission.READ_AUDIT,
        Permission.READ_ORGAN_STATUS
    },
    "SYSTEM_ADMIN": {
        p for p in Permission
    }
}

def has_permission(role: str, permission: Permission) -> bool:
    return permission in ROLE_PERMISSIONS.get(role, set())
