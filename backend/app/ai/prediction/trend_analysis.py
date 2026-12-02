"""
ORBIT Phase 4 — Lab Trend Intelligence & Biomarker Longitudinal Analysis.

Analyzes numerical observations over time for key biomarkers:
- Creatinine (Renal function)
- eGFR (Estimated Glomerular Filtration Rate)
- Hemoglobin (Anemia / Blood loss indicator)
- Blood Urea Nitrogen (BUN)
- ALT / AST (Hepatic enzymes)
- Fasting Glucose / HbA1c

OUTPUTS:
- Direction: STABLE | INCREASING | DECREASING | FLUCTUATING
- Linear slope (units per year / month)
- Number of observations & date range
- AI Confidence
- Clinical continuity summary (Grounded, non-prescriptive)

DISCLAIMER:
All lab trend outputs are decision-support insights and do NOT constitute a medical diagnosis.
"""
from __future__ import annotations

import math
from datetime import datetime
from typing import Any, Dict, List, Optional


# Standard reference ranges for synthetic biomarkers
REFERENCE_RANGES = {
    "CREATININE": {"min": 0.6, "max": 1.2, "unit": "mg/dL", "organ": "KIDNEY"},
    "EGFR":       {"min": 90.0, "max": 120.0, "unit": "mL/min/1.73m²", "organ": "KIDNEY"},
    "HEMOGLOBIN": {"min": 12.0, "max": 16.5, "unit": "g/dL", "organ": "HEMATIC"},
    "BUN":        {"min": 7.0, "max": 20.0, "unit": "mg/dL", "organ": "KIDNEY"},
    "ALT":        {"min": 7.0, "max": 56.0, "unit": "U/L", "organ": "LIVER"},
    "AST":        {"min": 10.0, "max": 40.0, "unit": "U/L", "organ": "LIVER"},
    "GLUCOSE":    {"min": 70.0, "max": 99.0, "unit": "mg/dL", "organ": "METABOLIC"},
    "HBA1C":      {"min": 4.0, "max": 5.6, "unit": "%", "organ": "METABOLIC"},
}


class LabTrendAnalyzer:
    """
    Computes statistical trends from longitudinal lab observation data.
    """

    @classmethod
    def analyze_biomarker(
        cls,
        biomarker_name: str,
        observations: List[Dict[str, Any]],  # [{date: "YYYY-MM-DD", value: 1.2, unit: "mg/dL", hospital_code?: "AIIMS"}]
    ) -> Dict[str, Any]:
        """
        Analyze a single biomarker's time-series data.
        """
        key = biomarker_name.upper().replace(" ", "_")
        ref_info = REFERENCE_RANGES.get(key, {"min": 0.0, "max": 100.0, "unit": "units", "organ": "GENERAL"})
        unit = ref_info.get("unit", "units")

        if not observations or len(observations) == 0:
            return {
                "biomarker": key,
                "direction": "INSUFFICIENT_DATA",
                "slope": 0.0,
                "n_obs": 0,
                "confidence": 0.0,
                "summary": f"No observation records found for {key}.",
                "observations": [],
                "reference_range": ref_info,
                "is_abnormal_latest": False,
            }

        # Sort chronologically
        sorted_obs = sorted(
            [o for o in observations if o.get("value") is not None],
            key=lambda x: str(x.get("date", ""))
        )

        n = len(sorted_obs)
        if n == 1:
            val = float(sorted_obs[0]["value"])
            is_abnormal = val < ref_info["min"] or val > ref_info["max"]
            return {
                "biomarker": key,
                "direction": "SINGLE_OBSERVATION",
                "slope": 0.0,
                "n_obs": 1,
                "confidence": 0.5,
                "summary": f"Single observation of {val} {unit} documented on {sorted_obs[0].get('date', 'N/A')}.",
                "observations": sorted_obs,
                "reference_range": ref_info,
                "is_abnormal_latest": is_abnormal,
                "latest_value": val,
            }

        # Convert dates to days relative to first observation for regression
        try:
            d0 = datetime.fromisoformat(str(sorted_obs[0]["date"])[:10])
            x_days = []
            y_vals = []
            for obs in sorted_obs:
                d_curr = datetime.fromisoformat(str(obs["date"])[:10])
                days = (d_curr - d0).days
                x_days.append(days)
                y_vals.append(float(obs["value"]))
        except Exception:
            # Fallback to index-based x
            x_days = list(range(n))
            y_vals = [float(o["value"]) for o in sorted_obs]

        # Calculate slope via Ordinary Least Squares (OLS)
        mean_x = sum(x_days) / n
        mean_y = sum(y_vals) / n
        denom = sum((x - mean_x) ** 2 for x in x_days)

        if denom == 0:
            slope_per_day = 0.0
        else:
            slope_per_day = sum((x_days[i] - mean_x) * (y_vals[i] - mean_y) for i in range(n)) / denom

        # Normalize slope to change per year (365 days)
        annual_slope = slope_per_day * 365.0 if denom != 0 else 0.0

        # Determine direction
        y_range = max(y_vals) - min(y_vals)
        mean_val = max(abs(mean_y), 0.001)
        relative_change = y_range / mean_val

        # Check for non-monotonic fluctuations
        diffs = [y_vals[i+1] - y_vals[i] for i in range(n-1)]
        sign_changes = sum(1 for i in range(len(diffs)-1) if (diffs[i] * diffs[i+1]) < 0)

        if sign_changes >= 2 and relative_change > 0.25:
            direction = "FLUCTUATING"
        elif annual_slope > (0.05 * mean_val):
            direction = "INCREASING"
        elif annual_slope < (-0.05 * mean_val):
            direction = "DECREASING"
        else:
            direction = "STABLE"

        # Calculate confidence based on sample count & span
        span_days = max(x_days) - min(x_days) if len(x_days) > 1 else 0
        conf = min(0.95, 0.4 + (n * 0.1) + (min(span_days, 730) / 1460 * 0.2))

        # Check if latest observation is out of reference range
        latest_val = y_vals[-1]
        is_abnormal_latest = latest_val < ref_info["min"] or latest_val > ref_info["max"]

        summary = cls._generate_summary(
            biomarker=key,
            direction=direction,
            annual_slope=annual_slope,
            unit=unit,
            n_obs=n,
            latest_val=latest_val,
            is_abnormal_latest=is_abnormal_latest,
            ref_info=ref_info,
        )

        return {
            "biomarker": key,
            "direction": direction,
            "annual_slope": round(annual_slope, 4),
            "n_obs": n,
            "confidence": round(conf, 2),
            "summary": summary,
            "observations": sorted_obs,
            "reference_range": ref_info,
            "latest_value": latest_val,
            "is_abnormal_latest": is_abnormal_latest,
        }

    @classmethod
    def _generate_summary(
        cls,
        biomarker: str,
        direction: str,
        annual_slope: float,
        unit: str,
        n_obs: int,
        latest_val: float,
        is_abnormal_latest: bool,
        ref_info: Dict,
    ) -> str:
        abnormal_desc = "outside normal range" if is_abnormal_latest else "within normal physiological limits"
        if direction == "INCREASING":
            return (
                f"{biomarker}: Progressive upward trend detected (+{annual_slope:.2f} {unit}/year across {n_obs} observations). "
                f"Latest value is {latest_val} {unit} ({abnormal_desc}: {ref_info['min']}-{ref_info['max']} {unit})."
            )
        elif direction == "DECREASING":
            return (
                f"{biomarker}: Downward trajectory detected ({annual_slope:.2f} {unit}/year across {n_obs} records). "
                f"Latest value is {latest_val} {unit} ({abnormal_desc})."
            )
        elif direction == "FLUCTUATING":
            return (
                f"{biomarker}: High variability / fluctuating trend observed across {n_obs} encounters. "
                f"Current level stands at {latest_val} {unit}."
            )
        else:
            return (
                f"{biomarker}: Stable baseline across {n_obs} observations ({latest_val} {unit}, {abnormal_desc})."
            )

    @classmethod
    def analyze_patient_lab_panel(
        cls,
        observations_by_biomarker: Dict[str, List[Dict[str, Any]]],
    ) -> Dict[str, Any]:
        """
        Analyze an entire panel of biomarkers for a patient.
        """
        trends = {}
        abnormal_count = 0
        deteriorating_count = 0

        for name, obs_list in observations_by_biomarker.items():
            result = cls.analyze_biomarker(name, obs_list)
            trends[result["biomarker"]] = result
            if result.get("is_abnormal_latest"):
                abnormal_count += 1
            if result.get("direction") in ("INCREASING", "DECREASING") and result.get("is_abnormal_latest"):
                # E.g., increasing creatinine or decreasing eGFR
                deteriorating_count += 1

        overall_trajectory = "STABLE"
        if deteriorating_count >= 2:
            overall_trajectory = "DETERIORATING"
        elif abnormal_count >= 1:
            overall_trajectory = "REVIEW_RECOMMENDED"

        return {
            "trends": trends,
            "total_biomarkers": len(trends),
            "abnormal_biomarkers_count": abnormal_count,
            "deteriorating_count": deteriorating_count,
            "overall_lab_trajectory": overall_trajectory,
        }
