"""
ORBIT Phase 4 — Interactive Scenario & What-If Simulation Engine.

Provides real-time dynamic simulation using real AI engines:
1. PRESET SCENARIO SIMULATOR:
   - Normal (Consistent multi-year records)
   - Legitimate Change (Documented nephrectomy with consent)
   - Unexplained Anomaly (Organ absent without procedure/consent)
   - Cross-Hospital Conflict (Hospital A vs Hospital B contradiction)
   - Care Gap & Deterioration (Missed follow-up + rising creatinine)
   - Multimodal Disagreement (Text vs Imaging conflict)

2. WHAT-IF ANALYSIS ENGINE:
   Allows toggling evidence variables on the fly and re-executing the full
   multimodal reasoning pipeline to observe exact risk score & confidence deltas.
"""
from __future__ import annotations

import datetime
from typing import Any, Dict, List, Optional

from backend.app.ai.multimodal.evidence_fusion import MultimodalFusionEngine
from backend.app.ai.prediction.trend_analysis import LabTrendAnalyzer
from backend.app.ai.prediction.care_gaps import CareGapDetector
from backend.app.ai.prediction.risk_prediction import PredictiveRiskEngine
from backend.app.ai.vision.image_comparator import ImageComparator
from backend.app.ai.nlp.nlp_pipeline import NLPPipeline


class ScenarioSimulatorService:
    """
    Simulates clinical cases through the live AI pipelines.
    """

    @classmethod
    def run_scenario(cls, scenario_type: str) -> Dict[str, Any]:
        """
        Dynamically construct and execute a full scenario through real AI modules.
        """
        s_type = scenario_type.upper()

        if s_type == "NORMAL":
            patient = {"patient_id": "SIM-NORM-01", "full_name": "Priya Sharma", "age": 34, "gender": "FEMALE"}
            organ = "RIGHT_KIDNEY"
            organ_status_change = False
            prev_status, curr_status = "PRESENT", "PRESENT"
            proc_found, consent_found = False, True
            img_result, img_conf = "CONSISTENT", 0.92
            text_confirm, text_negate, text_uncert = False, False, False
            temporal_gap = 0
            cross_conflict = False
            creatinine_obs = [
                {"date": "2023-05-10", "value": 0.85, "unit": "mg/dL"},
                {"date": "2024-06-12", "value": 0.88, "unit": "mg/dL"},
                {"date": "2025-08-14", "value": 0.90, "unit": "mg/dL"},
            ]
            doc_text = "Routine annual physical examination. Abdominal ultrasound visualizes bilateral kidneys with normal echogenicity and cortical thickness."

        elif s_type == "LEGITIMATE_CHANGE":
            patient = {"patient_id": "SIM-LEGIT-02", "full_name": "Vikram Patel", "age": 52, "gender": "MALE"}
            organ = "RIGHT_KIDNEY"
            organ_status_change = True
            prev_status, curr_status = "PRESENT", "ABSENT"
            proc_found, consent_found = True, True
            img_result, img_conf = "CONSISTENT", 0.89
            text_confirm, text_negate, text_uncert = True, False, False
            temporal_gap = 14
            cross_conflict = False
            creatinine_obs = [
                {"date": "2024-01-10", "value": 0.95, "unit": "mg/dL"},
                {"date": "2024-07-20", "value": 1.25, "unit": "mg/dL"}, # Post-op adaptation
            ]
            doc_text = "Operative Report: Patient underwent uncomplicated Right Radical Nephrectomy (CPT 50220) for 4.2cm renal cell carcinoma. Informed consent signed on 2024-07-15."

        elif s_type == "CROSS_HOSPITAL_CONFLICT":
            patient = {"patient_id": "SIM-CONF-04", "full_name": "Ananya Rao", "age": 41, "gender": "FEMALE"}
            organ = "RIGHT_KIDNEY"
            organ_status_change = True
            prev_status, curr_status = "PRESENT", "ABSENT"
            proc_found, consent_found = False, False
            img_result, img_conf = "UNCERTAIN", 0.55
            text_confirm, text_negate, text_uncert = False, True, False
            temporal_gap = 21
            cross_conflict = True
            creatinine_obs = [
                {"date": "2025-01-05", "value": 0.90, "unit": "mg/dL"},
                {"date": "2025-01-26", "value": 1.80, "unit": "mg/dL"},
            ]
            doc_text = "Emergency department consultation at Metro Health. Abdominal CT indicates non-visualization of right renal shadow. No prior surgical documentation available."

        elif s_type == "MULTIMODAL_DISAGREEMENT":
            patient = {"patient_id": "SIM-MM-05", "full_name": "Kavita Nair", "age": 39, "gender": "FEMALE"}
            organ = "RIGHT_KIDNEY"
            organ_status_change = False
            prev_status, curr_status = "PRESENT", "PRESENT"
            proc_found, consent_found = False, False
            img_result, img_conf = "POTENTIAL_CHANGE", 0.74 # Image disagrees with text
            text_confirm, text_negate, text_uncert = True, False, False
            temporal_gap = 30
            cross_conflict = False
            creatinine_obs = [{"date": "2025-03-01", "value": 1.10, "unit": "mg/dL"}]
            doc_text = "Clinical note: Patient reports no surgical interventions. Bilateral kidneys noted as present on preliminary physical evaluation."

        else: # UNEXPLAINED_CHANGE (Default High Risk Anomaly)
            patient = {"patient_id": "SIM-ANOM-03", "full_name": "Rahul Verma", "age": 46, "gender": "MALE"}
            organ = "RIGHT_KIDNEY"
            organ_status_change = True
            prev_status, curr_status = "PRESENT", "ABSENT"
            proc_found, consent_found = False, False
            img_result, img_conf = "POTENTIAL_CHANGE", 0.88
            text_confirm, text_negate, text_uncert = False, True, False
            temporal_gap = 210
            cross_conflict = False
            creatinine_obs = [
                {"date": "2023-02-15", "value": 0.85, "unit": "mg/dL"},
                {"date": "2024-09-20", "value": 1.75, "unit": "mg/dL"},
            ]
            doc_text = "Abdominal CT scan performed for acute flank pain. Right renal fossa appears completely empty. No surgical history of nephrectomy documented in EMR."

        # Execute Live Multimodal Fusion
        fusion = MultimodalFusionEngine.fuse(
            patient_id=patient["patient_id"],
            organ=organ,
            organ_status_change=organ_status_change,
            previous_status=prev_status,
            current_status=curr_status,
            text_confirms_change=text_confirm,
            text_negates_change=text_negate,
            text_uncertainty=text_uncert,
            image_comparison_result=img_result,
            image_confidence=img_conf,
            procedure_found=proc_found,
            consent_found=consent_found,
            supporting_evidence_count=3 if proc_found and consent_found else 0,
            temporal_gap_days=temporal_gap,
            cross_hospital_conflict=cross_conflict,
            lab_change_detected=len(creatinine_obs) > 1 and creatinine_obs[-1]["value"] > 1.4,
            data_completeness=0.85 if proc_found else 0.50,
        )

        # Execute Live Lab Trend Analysis
        lab_trends = LabTrendAnalyzer.analyze_biomarker("CREATININE", creatinine_obs)

        # Execute Live Document NLP
        nlp_out = NLPPipeline.process_text(doc_text)

        # Execute Predictive Risk Engine
        pred = PredictiveRiskEngine.predict_all_risks(
            patient_data=patient,
            encounters=[{"start_date": "2024-01-01", "hospital_code": "HOSP_A"}],
            procedures=[{"description": "Radical Nephrectomy"}] if proc_found else [],
            diagnoses=[{"description": "Renal mass"}] if proc_found else [],
            medications=[],
            observations=creatinine_obs,
            organ_events=[{"organ": organ, "status": prev_status}, {"organ": organ, "status": curr_status}],
            consents=[{"purpose": "Surgical"}] if consent_found else [],
            creatinine_slope=lab_trends.get("annual_slope", 0.0),
        )

        return {
            "scenario": s_type,
            "patient": patient,
            "clinical_narrative": doc_text,
            "fusion_result": fusion,
            "lab_trend_result": lab_trends,
            "nlp_entities_extracted": nlp_out.get("entities", []),
            "predictive_risks": pred["predictions"],
            "simulated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }

    @classmethod
    def run_what_if(
        cls,
        base_scenario: str,
        add_procedure: bool = False,
        add_consent: bool = False,
        set_image_state: str = "POTENTIAL_CHANGE", # CONSISTENT | POTENTIAL_CHANGE | UNCERTAIN
        add_cross_hospital_conflict: bool = False,
        temporal_gap_days: int = 180,
    ) -> Dict[str, Any]:
        """
        Runs baseline scenario, applies What-If perturbations, and re-executes AI engine.
        Returns clear before-and-after comparison.
        """
        # Baseline execution
        base = cls.run_scenario(base_scenario)
        base_fusion = base["fusion_result"]

        # Perturbed re-execution
        organ = base_fusion["organ"]
        organ_status_change = base_fusion["organ_status_change"]
        prev_st = base_fusion["previous_status"]
        curr_st = base_fusion["current_status"]

        new_proc_found = True if add_procedure else (base_scenario.upper() == "LEGITIMATE_CHANGE")
        new_consent_found = True if add_consent else (base_scenario.upper() == "LEGITIMATE_CHANGE")

        perturbed_fusion = MultimodalFusionEngine.fuse(
            patient_id=base["patient"]["patient_id"],
            organ=organ,
            organ_status_change=organ_status_change,
            previous_status=prev_st,
            current_status=curr_st,
            text_confirms_change=new_proc_found,
            text_negates_change=not new_proc_found if organ_status_change else False,
            text_uncertainty=False,
            image_comparison_result=set_image_state,
            image_confidence=0.88 if set_image_state != "UNCERTAIN" else 0.50,
            procedure_found=new_proc_found,
            consent_found=new_consent_found,
            supporting_evidence_count=4 if new_proc_found and new_consent_found else 0,
            temporal_gap_days=temporal_gap_days,
            cross_hospital_conflict=add_cross_hospital_conflict,
            lab_change_detected=True,
            data_completeness=0.90 if new_proc_found else 0.50,
        )

        score_delta = perturbed_fusion["risk_score"] - base_fusion["risk_score"]

        # Summary of reason delta
        reasons_resolved = [r for r in base_fusion["contradicting_evidence"] if r not in perturbed_fusion["contradicting_evidence"]]
        reasons_added = [r for r in perturbed_fusion["contradicting_evidence"] if r not in base_fusion["contradicting_evidence"]]

        explanation = (
            f"Risk score changed by {score_delta:+d} points (from {base_fusion['risk_score']} to {perturbed_fusion['risk_score']}). "
            f"Classification shifted from {base_fusion['risk_category']} → {perturbed_fusion['risk_category']}."
        )

        return {
            "base_scenario": base_scenario,
            "perturbations_applied": {
                "add_procedure": add_procedure,
                "add_consent": add_consent,
                "set_image_state": set_image_state,
                "add_cross_hospital_conflict": add_cross_hospital_conflict,
                "temporal_gap_days": temporal_gap_days,
            },
            "before": {
                "risk_score": base_fusion["risk_score"],
                "risk_category": base_fusion["risk_category"],
                "fusion_score": base_fusion["fusion_score"],
                "contradicting_evidence": base_fusion["contradicting_evidence"],
                "confidence_breakdown": base_fusion["confidence_breakdown"],
            },
            "after": {
                "risk_score": perturbed_fusion["risk_score"],
                "risk_category": perturbed_fusion["risk_category"],
                "fusion_score": perturbed_fusion["fusion_score"],
                "contradicting_evidence": perturbed_fusion["contradicting_evidence"],
                "confidence_breakdown": perturbed_fusion["confidence_breakdown"],
            },
            "deltas": {
                "score_change": score_delta,
                "reasons_resolved": reasons_resolved,
                "reasons_added": reasons_added,
                "explanation": explanation,
            }
        }
