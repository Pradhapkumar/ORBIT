"""
ORBIT Phase 4 — Longitudinal Health Trajectory Engine.

Synthesizes multiple clinical dimensions over years:
- Chronic condition persistence & new diagnoses
- Medication stability & adjustments
- Inpatient/Emergency admission recurrence
- Organ health progression
- Lab trend trajectory

Outputs:
- Trajectory classification: STABLE | IMPROVING | DETERIORATING | UNCERTAIN
- Grounded milestone trajectory
- Clinical continuity summary
"""
from __future__ import annotations

import datetime
from typing import Any, Dict, List, Optional

from backend.app.ai.prediction.trend_analysis import LabTrendAnalyzer


class HealthTrajectoryEngine:
    """
    Synthesizes longitudinal multi-year health trajectories from clinical events.
    """

    @classmethod
    def evaluate_trajectory(
        cls,
        patient_id: str,
        diagnoses: List[Dict[str, Any]],        # [{code, description, date, status}]
        medications: List[Dict[str, Any]],      # [{name, dosage, start_date, end_date, status}]
        encounters: List[Dict[str, Any]],       # [{encounter_type, start_date, hospital_code}]
        organ_events: List[Dict[str, Any]],     # [{organ, status, event_date}]
        lab_panel: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Evaluate full multi-year health trajectory.
        """
        # 1. Chronic Conditions Analysis
        condition_timeline = cls._analyze_conditions(diagnoses)

        # 2. Admission Frequency
        admissions = [e for e in encounters if str(e.get("encounter_type", "")).upper() in ("INPATIENT", "EMERGENCY")]
        admission_count = len(admissions)

        # 3. Organ Status Continuity
        organ_changes = cls._analyze_organ_continuity(organ_events)

        # 4. Lab Trend Assessment
        lab_trajectory = lab_panel.get("overall_lab_trajectory", "STABLE") if lab_panel else "STABLE"

        # 5. Medication Regimen Stability
        active_meds = [m for m in medications if m.get("status") == "ACTIVE"]

        # 6. Overall Trajectory Determination
        score = 0
        reasons = []

        if admission_count >= 3:
            score += 2
            reasons.append(f"Recurrent hospital encounters ({admission_count} inpatient/emergency admissions on record).")
        elif admission_count == 1:
            reasons.append("Single isolated hospital admission recorded.")

        if organ_changes.get("unexplained_changes_count", 0) > 0:
            score += 3
            reasons.append("Unexplained organ status transition noted in historical records.")
        elif organ_changes.get("total_organs_tracked", 0) > 0:
            reasons.append("Organ statuses documented consistently across tracking period.")

        if lab_trajectory == "DETERIORATING":
            score += 2
            reasons.append("Multi-biomarker lab trends indicate progressive physiological decline.")
        elif lab_trajectory == "REVIEW_RECOMMENDED":
            score += 1
            reasons.append("Isolated abnormal lab values identified in latest panel.")

        new_chronic_count = sum(1 for c in condition_timeline if c.get("is_new_chronic"))
        if new_chronic_count >= 2:
            score += 1
            reasons.append(f"{new_chronic_count} new chronic conditions documented during tracking interval.")

        # Classify trajectory
        if len(encounters) == 0 and len(diagnoses) == 0 and not lab_panel and not organ_events:
            trajectory = "UNCERTAIN"
            confidence = 0.40
            summary = "Insufficient longitudinal data points to establish a confident trajectory."
        elif score >= 4:
            trajectory = "DETERIORATING"
            confidence = 0.85
            summary = "Multi-factor clinical trajectory indicates progressive health complexity requiring continuity review."
        elif score >= 2:
            trajectory = "STABLE_WITH_COMPLEXITY"
            confidence = 0.80
            summary = "Overall stable baseline with monitored chronic conditions and active medical management."
        elif score == 0:
            trajectory = "STABLE"
            confidence = 0.90
            summary = "Longitudinal health profile reflects stable physiological baseline and consistent records."
        else:
            trajectory = "STABLE"
            confidence = 0.75
            summary = "Clinical parameters demonstrate overall continuity with minimal flagged variations."

        return {
            "patient_id": patient_id,
            "trajectory": trajectory,
            "confidence": confidence,
            "summary": summary,
            "reasons": reasons,
            "chronic_conditions": condition_timeline,
            "total_encounters": len(encounters),
            "emergency_inpatient_count": admission_count,
            "active_medications_count": len(active_meds),
            "organ_continuity": organ_changes,
            "lab_trajectory": lab_trajectory,
            "disclaimer": "Longitudinal health trajectory analysis is a clinical summary aid and does not constitute a diagnostic assessment.",
        }

    @classmethod
    def _analyze_conditions(cls, diagnoses: List[Dict]) -> List[Dict[str, Any]]:
        sorted_dx = sorted(diagnoses, key=lambda d: str(d.get("date", "")))
        seen = {}
        for dx in sorted_dx:
            code = dx.get("code", "UNKNOWN")
            desc = dx.get("description", code)
            date_str = str(dx.get("date", ""))[:10]
            if code not in seen:
                seen[code] = {
                    "code": code,
                    "description": desc,
                    "first_documented": date_str,
                    "last_documented": date_str,
                    "occurrences": 1,
                    "is_new_chronic": dx.get("status") == "CHRONIC",
                }
            else:
                seen[code]["last_documented"] = date_str
                seen[code]["occurrences"] += 1

        return list(seen.values())

    @classmethod
    def _analyze_organ_continuity(cls, organ_events: List[Dict]) -> Dict[str, Any]:
        by_organ = {}
        for ev in organ_events:
            org = ev.get("organ", "UNKNOWN")
            by_organ.setdefault(org, []).append(ev)

        unexplained = 0
        organ_summaries = {}
        for org, evs in by_organ.items():
            evs_sorted = sorted(evs, key=lambda x: str(x.get("event_date", "")))
            statuses = [e.get("status") for e in evs_sorted]
            has_transition = len(set(statuses)) > 1
            if has_transition and "ABSENT" in statuses and "PRESENT" in statuses:
                unexplained += 1
            organ_summaries[org] = {
                "events_count": len(evs),
                "latest_status": statuses[-1] if statuses else "UNKNOWN",
                "has_transition": has_transition,
            }

        return {
            "total_organs_tracked": len(by_organ),
            "unexplained_changes_count": unexplained,
            "organs": organ_summaries,
        }
