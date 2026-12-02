from typing import Dict, Any
from backend.app.models.patient import Patient
from backend.app.models.clinical import Encounter, Observation, Procedure, DiagnosticReport
from backend.app.models.consent import Consent

class FHIRMapper:
    """
    Translates internal ORBIT models into HL7 FHIR (R4) compliant JSON resources.
    Prepared for future ABDM / NOTTO / EHR interoperability.
    """

    @staticmethod
    def to_fhir_patient(patient: Patient) -> Dict[str, Any]:
        return {
            "resourceType": "Patient",
            "id": str(patient.id),
            "identifier": [
                {
                    "system": "https://orbit.healthcare/patients",
                    "value": patient.patient_id
                }
            ],
            "name": [
                {
                    "use": "official",
                    "family": patient.last_name,
                    "given": [patient.first_name]
                }
            ],
            "gender": patient.gender.lower() if patient.gender in ["MALE", "FEMALE", "OTHER"] else "unknown",
            "birthDate": patient.date_of_birth,
            "telecom": [
                {"system": "phone", "value": patient.phone} if patient.phone else {},
                {"system": "email", "value": patient.email} if patient.email else {}
            ],
            "extension": [
                {
                    "url": "https://orbit.healthcare/fhir/StructureDefinition/blood-group",
                    "valueString": patient.blood_group
                }
            ]
        }

    @staticmethod
    def to_fhir_encounter(encounter: Encounter) -> Dict[str, Any]:
        return {
            "resourceType": "Encounter",
            "id": str(encounter.id),
            "status": "finished" if encounter.status == "COMPLETED" else "in-progress",
            "class": {
                "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                "code": "AMB" if encounter.encounter_type == "OUTPATIENT" else "IMP",
                "display": encounter.encounter_type
            },
            "subject": {
                "reference": f"Patient/{encounter.patient_id}"
            },
            "period": {
                "start": encounter.start_date.isoformat(),
                "end": encounter.end_date.isoformat() if encounter.end_date else None
            },
            "reasonCode": [
                {
                    "text": encounter.reason
                }
            ]
        }

    @staticmethod
    def to_fhir_procedure(procedure: Procedure) -> Dict[str, Any]:
        return {
            "resourceType": "Procedure",
            "id": str(procedure.id),
            "status": "completed" if procedure.status == "COMPLETED" else "in-progress",
            "code": {
                "coding": [
                    {
                        "system": "http://www.ama-assn.org/go/cpt",
                        "code": procedure.code,
                        "display": procedure.description
                    }
                ],
                "text": procedure.description
            },
            "subject": {
                "reference": f"Patient/{procedure.patient_id}"
            },
            "performedDateTime": procedure.procedure_date.isoformat()
        }

    @staticmethod
    def to_fhir_consent(consent: Consent) -> Dict[str, Any]:
        return {
            "resourceType": "Consent",
            "id": str(consent.id),
            "status": "active" if consent.status == "GRANTED" else "inactive",
            "scope": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/consentscope",
                        "code": "patient-privacy",
                        "display": consent.requested_scope
                    }
                ]
            },
            "patient": {
                "reference": f"Patient/{consent.patient_id}"
            },
            "dateTime": consent.granted_at.isoformat(),
            "period": {
                "start": consent.granted_at.isoformat(),
                "end": consent.expires_at.isoformat()
            }
        }
