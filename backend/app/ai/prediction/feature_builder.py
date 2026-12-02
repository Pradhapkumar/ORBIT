"""
ORBIT Phase 4 — Predictive Feature Vector Builder.

Transforms structured multi-hospital patient data into numerical feature vectors
suitable for transparent ML predictive models (Random Forest, Logistic Regression).

FEATURES CONSTRUCTED:
- total_encounters: int
- hospital_count: int (cross-hospital dispersion)
- timeline_span_days: int
- max_encounter_gap_days: int
- chronic_condition_count: int
- active_medication_count: int
- procedure_count: int
- surgical_procedure_count: int
- organ_status_changes_count: int
- missing_procedure_flag: 0 or 1
- missing_consent_flag: 0 or 1
- abnormal_lab_count: int
- creatinine_slope: float
- care_gaps_count: int
- data_completeness_ratio: float (0.0 to 1.0)
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Tuple


FEATURE_NAMES = [
    "total_encounters",
    "hospital_count",
    "timeline_span_days",
    "max_encounter_gap_days",
    "chronic_condition_count",
    "active_medication_count",
    "procedure_count",
    "surgical_procedure_count",
    "organ_status_changes_count",
    "missing_procedure_flag",
    "missing_consent_flag",
    "abnormal_lab_count",
    "creatinine_slope",
    "care_gaps_count",
    "data_completeness_ratio",
]


class FeatureBuilder:
    """
    Builds tabular feature vectors and feature dictionaries from patient records.
    """

    @classmethod
    def build_features(
        cls,
        patient_data: Dict[str, Any],
        encounters: List[Dict[str, Any]],
        procedures: List[Dict[str, Any]],
        diagnoses: List[Dict[str, Any]],
        medications: List[Dict[str, Any]],
        observations: List[Dict[str, Any]],
        organ_events: List[Dict[str, Any]],
        consents: List[Dict[str, Any]],
        care_gaps: Optional[List[Dict[str, Any]]] = None,
        creatinine_slope: float = 0.0,
    ) -> Tuple[List[float], Dict[str, float]]:
        """
        Returns:
            (vector: List[float], feature_dict: Dict[str, float])
        """
        # 1. Encounter metrics
        total_encounters = len(encounters)
        hospitals = {e.get("hospital_code") or e.get("hospital_id") for e in encounters if e.get("hospital_code") or e.get("hospital_id")}
        hospital_count = len(hospitals)

        dates = []
        for e in encounters:
            d = cls._parse_date(e.get("start_date"))
            if d:
                dates.append(d)
        dates.sort()

        if len(dates) >= 2:
            timeline_span_days = (dates[-1] - dates[0]).days
            gaps = [(dates[i+1] - dates[i]).days for i in range(len(dates)-1)]
            max_gap_days = max(gaps) if gaps else 0
        elif len(dates) == 1:
            timeline_span_days = 0
            max_gap_days = 0
        else:
            timeline_span_days = 0
            max_gap_days = 0

        # 2. Diagnoses & Meds
        chronic_count = sum(1 for d in diagnoses if d.get("status") == "CHRONIC" or any(kw in str(d.get("description", "")).lower() for kw in ["hypertension", "diabetes", "ckd"]))
        active_meds = sum(1 for m in medications if m.get("status") == "ACTIVE")

        # 3. Procedures
        procedure_count = len(procedures)
        surgical_count = sum(1 for p in procedures if str(p.get("category", "")).upper() == "SURGICAL" or any(kw in str(p.get("description", "")).lower() for kw in ["nephrectomy", "surgery", "transplant", "excision"]))

        # 4. Organ Status & Gaps
        by_organ = {}
        for ev in organ_events:
            by_organ.setdefault(ev.get("organ"), []).append(ev.get("status"))
        organ_changes = sum(1 for org, stats in by_organ.items() if len(set(stats)) > 1)

        # Flag missing procedure/consent for any organ change
        missing_proc_flag = 1.0 if (organ_changes > 0 and procedure_count == 0) else 0.0
        missing_consent_flag = 1.0 if (organ_changes > 0 and len(consents) == 0) else 0.0

        # 5. Labs & Care Gaps
        abnormal_lab_count = sum(1 for o in observations if cls._is_lab_abnormal(o))
        care_gaps_count = len(care_gaps) if care_gaps else 0

        # 6. Data Completeness Ratio
        completeness_elements = [
            1.0 if total_encounters > 0 else 0.0,
            1.0 if len(diagnoses) > 0 else 0.0,
            1.0 if len(observations) > 0 else 0.0,
            1.0 if len(organ_events) > 0 else 0.0,
            1.0 if len(consents) > 0 else 0.0,
        ]
        completeness_ratio = sum(completeness_elements) / len(completeness_elements)

        feat_dict: Dict[str, float] = {
            "total_encounters": float(total_encounters),
            "hospital_count": float(hospital_count),
            "timeline_span_days": float(timeline_span_days),
            "max_encounter_gap_days": float(max_gap_days),
            "chronic_condition_count": float(chronic_count),
            "active_medication_count": float(active_meds),
            "procedure_count": float(procedure_count),
            "surgical_procedure_count": float(surgical_count),
            "organ_status_changes_count": float(organ_changes),
            "missing_procedure_flag": float(missing_proc_flag),
            "missing_consent_flag": float(missing_consent_flag),
            "abnormal_lab_count": float(abnormal_lab_count),
            "creatinine_slope": float(creatinine_slope),
            "care_gaps_count": float(care_gaps_count),
            "data_completeness_ratio": float(completeness_ratio),
        }

        vector = [feat_dict[k] for k in FEATURE_NAMES]
        return vector, feat_dict

    @classmethod
    def _parse_date(cls, s: Any) -> Optional[datetime]:
        if not s:
            return None
        try:
            return datetime.fromisoformat(str(s)[:10])
        except Exception:
            return None

    @classmethod
    def _is_lab_abnormal(cls, obs: Dict) -> bool:
        code = str(obs.get("code", "")).upper()
        val = obs.get("value")
        if val is None:
            return False
        try:
            v = float(val)
            if "CREATININE" in code:
                return v < 0.6 or v > 1.2
            if "HEMOGLOBIN" in code or "HB" in code:
                return v < 12.0 or v > 16.5
            if "GLUCOSE" in code:
                return v < 70.0 or v > 120.0
            return False
        except Exception:
            return False
