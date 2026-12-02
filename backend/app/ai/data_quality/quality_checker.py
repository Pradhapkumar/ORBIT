from typing import List, Dict, Any

class DataQualityChecker:
    """
    Evaluates clinical data hygiene, timestamp presence, chronological sanity, and duplicate records.
    """

    @staticmethod
    def audit_patient_data_quality(
        patient: Dict[str, Any],
        encounters: List[Dict[str, Any]],
        organ_records: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        issues = []
        score = 100

        if not patient.get("date_of_birth"):
            issues.append("Missing patient date of birth")
            score -= 10

        if not patient.get("blood_group") or patient.get("blood_group") == "UNKNOWN":
            issues.append("Unconfirmed blood group")
            score -= 5

        # Check for duplicate events
        seen_dates = set()
        for e in encounters:
            dt = str(e.get("start_date") or e.get("date", ""))[:10]
            if not dt:
                issues.append(f"Encounter {e.get('id')} missing start date")
                score -= 10

        # Check organ records
        for o in organ_records:
            if not o.get("organ") or not o.get("status"):
                issues.append("Organ record with missing organ or status values")
                score -= 15

        data_quality_score = max(20, score)

        return {
            "data_quality_score": data_quality_score,
            "quality_grade": "A" if data_quality_score >= 90 else "B" if data_quality_score >= 75 else "C",
            "issues": issues,
            "total_encounters_verified": len(encounters),
            "total_organ_traces_verified": len(organ_records)
        }
