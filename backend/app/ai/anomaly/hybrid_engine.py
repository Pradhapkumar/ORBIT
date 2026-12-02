from typing import Dict, Any, List
from backend.app.ai.rules.clinical_rules import ClinicalRuleEngine
from backend.app.ai.evidence.evidence_correlator import EvidenceCorrelator
from backend.app.ai.evidence.evidence_gap import EvidenceGapDetector
from backend.app.ai.anomaly.ensemble import EnsembleAnomalyDetector
from backend.app.ai.anomaly.feature_engineering import FeatureExtractor
from backend.app.ai.anomaly.risk_scoring import TransparentRiskEngine

class HybridClinicalIntelligenceEngine:
    """
    Core AI fusion engine integrating NLP, Temporal state transitions,
    Clinical rule validations, Evidence graphs, and ML ensemble models.
    """

    _ensemble = None

    @classmethod
    def get_ensemble(cls) -> EnsembleAnomalyDetector:
        if cls._ensemble is None:
            cls._ensemble = EnsembleAnomalyDetector()
        return cls._ensemble

    @classmethod
    def analyze_patient(
        cls,
        patient_data: Dict[str, Any],
        organ_events: List[Dict[str, Any]],
        procedures: List[Dict[str, Any]],
        reports: List[Dict[str, Any]],
        consents: List[Dict[str, Any]],
        target_organ: str = "RIGHT_KIDNEY"
    ) -> Dict[str, Any]:
        # Filter organ history for target organ
        target_organs = [o for o in organ_events if o.get("organ") == target_organ]
        target_organs.sort(key=lambda x: str(x.get("event_date") or x.get("date", "")))

        if not target_organs:
            previous_status = "UNKNOWN"
            current_status = "UNKNOWN"
            has_organ_change = False
        elif len(target_organs) == 1:
            previous_status = target_organs[0].get("status", "UNKNOWN")
            current_status = previous_status
            has_organ_change = False
        else:
            previous_status = target_organs[-2].get("status", "UNKNOWN")
            current_status = target_organs[-1].get("status", "UNKNOWN")
            has_organ_change = (previous_status == "PRESENT" and current_status == "ABSENT")

        # 1. Correlate Evidence
        transition_info = {
            "organ": target_organ,
            "previous_status": previous_status,
            "current_status": current_status,
            "current_date": target_organs[-1].get("event_date") if target_organs else None
        }
        correlation = EvidenceCorrelator.correlate_transition_with_evidence(
            transition=transition_info,
            procedures=procedures,
            reports=reports,
            consents=consents
        )

        # 2. Check Evidence Gap
        evidence_gap = EvidenceGapDetector.evaluate_evidence_gap(
            organ=target_organ,
            previous_status=previous_status,
            current_status=current_status,
            correlation_result=correlation
        )

        has_procedure = len(correlation["supporting_procedures"]) > 0
        has_consent = len(correlation["matching_consents"]) > 0
        has_report = len(correlation["supporting_reports"]) > 0
        is_legitimate_surgery = correlation["is_explained"]

        # 3. Evaluate Clinical Rules
        rules_eval = ClinicalRuleEngine.evaluate_rules(
            organ=target_organ,
            previous_status=previous_status,
            current_status=current_status,
            has_procedure=has_procedure,
            has_consent=has_consent,
            has_report=has_report
        )

        # 4. ML Anomaly Feature Extraction & Prediction
        feature_context = {
            "organ_status_change": 1 if has_organ_change else 0,
            "procedure_present": 1 if has_procedure else 0,
            "consent_present": 1 if has_consent else 0,
            "supporting_evidence_count": len(correlation["supporting_reports"]) + len(correlation["supporting_procedures"]),
            "timeline_gap_days": 365,
            "conflicting_records_count": 0,
            "cross_hospital_conflicts": 1 if (has_organ_change and not has_procedure) else 0,
            "record_edit_count": 0,
            "data_completeness": 1.0,
            "semantic_conflict_score": 0.8 if (has_organ_change and not has_procedure) else 0.0
        }
        feat_vec = FeatureExtractor.extract_features(feature_context)
        ml_result = cls.get_ensemble().predict(feat_vec)

        # 5. Transparent Risk Scoring
        risk_eval = TransparentRiskEngine.calculate_risk(
            has_organ_change=has_organ_change,
            has_procedure=has_procedure,
            is_legitimate_surgery=is_legitimate_surgery,
            has_evidence_gap=(evidence_gap is not None),
            has_conflict=(rules_eval["classification"] == "HIGH_RISK_ANOMALY" and not has_organ_change),
            has_temporal_gap=False,
            ml_anomaly_score=ml_result["anomaly_score"]
        )

        # Source event IDs for provenance
        source_event_ids = [
            str(o.get("id") or o.get("reference_id")) for o in target_organs if o.get("id") or o.get("reference_id")
        ]
        for p in procedures:
            if p.get("id"):
                source_event_ids.append(str(p["id"]))
        for r in reports:
            if r.get("id"):
                source_event_ids.append(str(r["id"]))

        return {
            "patient_id": str(patient_data.get("patient_id") or patient_data.get("id")),
            "organ": target_organ,
            "previous_status": previous_status,
            "current_status": current_status,
            "classification": "HIGH_RISK_ANOMALY" if risk_eval["risk_category"] == "HIGH_RISK" else rules_eval["classification"],
            "risk_score": risk_eval["risk_score"],
            "risk_category": risk_eval["risk_category"],
            "reasons": rules_eval["reasons"] + [f["description"] for f in risk_eval["contributing_factors"]],
            "contributing_factors": risk_eval["contributing_factors"],
            "evidence": [f"EV-{eid[:8]}" for eid in source_event_ids],
            "missing_evidence": evidence_gap.get("missing_evidence", []) if evidence_gap else [],
            "recommendation": risk_eval["recommendation"],
            "ml_anomaly_score": ml_result["anomaly_score"],
            "model_provenance": {
                "engine": "ORBIT Hybrid Clinical Intelligence Engine v2.0",
                "rules_evaluated": rules_eval["triggered_rules"],
                "ml_model": ml_result["model"],
                "source_events_count": len(source_event_ids)
            }
        }
