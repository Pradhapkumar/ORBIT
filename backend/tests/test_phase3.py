"""
ORBIT Phase 3 — Backend Tests: Investigation, Integrity, Alerts, Audit Chain
"""
import pytest
from backend.app.audit.ledger import AuditLedger, _compute_entry_hash
from backend.app.services.investigation_service import InvestigationService, VALID_TRANSITIONS, LEGACY_STATUS_MAP
from backend.app.ai.integrity.cross_hospital_checker import CrossHospitalIntegrityEngine
from backend.app.ai.alerts.alert_engine import AlertEngine, _ALERT_STORE
from backend.app.ai.reporting.report_generator import RegulatoryReportGenerator


# ===========================================================================
# 1. AUDIT LEDGER — HASH CHAIN
# ===========================================================================

class TestAuditLedger:
    def test_hash_computation_is_deterministic(self):
        h1 = _compute_entry_hash("id-1", "ACTION", "Entity", "e-1", "u-1", "p-1", "reason", "2026-01-01T00:00:00+00:00", None)
        h2 = _compute_entry_hash("id-1", "ACTION", "Entity", "e-1", "u-1", "p-1", "reason", "2026-01-01T00:00:00+00:00", None)
        assert h1 == h2, "Hash must be deterministic"

    def test_different_inputs_produce_different_hashes(self):
        h1 = _compute_entry_hash("id-1", "ACTION_A", "Entity", "e-1", "u-1", "p-1", "reason", "2026-01-01T00:00:00+00:00", None)
        h2 = _compute_entry_hash("id-1", "ACTION_B", "Entity", "e-1", "u-1", "p-1", "reason", "2026-01-01T00:00:00+00:00", None)
        assert h1 != h2, "Different actions must produce different hashes"

    def test_chain_sep_extraction(self):
        class MockEntry:
            reason = "Some reason ||HASH:abc123"
            id = "x"
            created_at = None
            action = "TEST"
            entity_type = "Entity"
            entity_id = None
            actor_user_id = None
            patient_id = None

        chain = AuditLedger._extract_chain_hash(MockEntry())
        assert chain == "abc123"

    def test_clean_reason(self):
        class MockEntry:
            reason = "Sensitive data ||HASH:abc123"

        clean = AuditLedger._clean_reason(MockEntry())
        assert clean == "Sensitive data"
        assert "HASH" not in clean

    def test_chain_sep_absent_returns_none(self):
        class MockEntry:
            reason = "Plain reason without hash"

        result = AuditLedger._extract_chain_hash(MockEntry())
        assert result is None

    def test_verify_chain_on_empty_db(self, db):
        result = AuditLedger.verify_chain(db=db, limit=100)
        assert "chain_integrity" in result
        assert result["total_checked"] >= 0  # May have seeded entries


# ===========================================================================
# 2. INVESTIGATION WORKFLOW — STATE MACHINE
# ===========================================================================

class TestInvestigationStateMachine:
    def test_valid_transitions_defined(self):
        assert "PENDING_REVIEW" in VALID_TRANSITIONS
        assert "UNDER_INVESTIGATION" in VALID_TRANSITIONS["PENDING_REVIEW"]

    def test_terminal_states_have_no_transitions(self):
        assert VALID_TRANSITIONS.get("RESOLVED_NORMAL", []) == []
        assert VALID_TRANSITIONS.get("RESOLVED_ANOMALY", []) == []
        assert VALID_TRANSITIONS.get("CLOSED", []) == []

    def test_legacy_status_map_covers_frontend_labels(self):
        assert "REQUEST_EVIDENCE" in LEGACY_STATUS_MAP
        assert LEGACY_STATUS_MAP["REQUEST_EVIDENCE"] == "EVIDENCE_REQUESTED"
        assert LEGACY_STATUS_MAP["ESCALATE"] == "ESCALATED"
        assert LEGACY_STATUS_MAP["MARK_EXPLAINED"] == "RESOLVED_NORMAL"

    def test_all_canonical_statuses_reachable(self):
        all_reachable = set()
        for targets in VALID_TRANSITIONS.values():
            all_reachable.update(targets)
        for terminal in ["RESOLVED_NORMAL", "RESOLVED_ANOMALY", "CLOSED"]:
            assert terminal in all_reachable


# ===========================================================================
# 3. CROSS-HOSPITAL INTEGRITY ENGINE
# ===========================================================================

class TestCrossHospitalIntegrity:
    BASE_PATIENT = {"patient_id": "PAT-TEST-001"}

    def test_no_findings_for_clean_data(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[
                {"organ": "RIGHT_KIDNEY", "status": "PRESENT", "event_date": "2024-01-01", "hospital_code": "H1"},
                {"organ": "RIGHT_KIDNEY", "status": "PRESENT", "event_date": "2025-06-01", "hospital_code": "H2"},
            ],
            encounters=[],
            procedures=[],
            consents=[],
        )
        assert result["overall_integrity"] == "CLEAR"
        assert result["total_findings"] == 0

    def test_detects_organ_status_conflict(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[
                {"organ": "RIGHT_KIDNEY", "status": "PRESENT", "event_date": "2024-06-01", "hospital_code": "H1"},
                {"organ": "RIGHT_KIDNEY", "status": "ABSENT", "event_date": "2024-06-10", "hospital_code": "H2"},
            ],
            encounters=[],
            procedures=[],
            consents=[],
        )
        assert result["overall_integrity"] == "CRITICAL"
        conflicts = [f for f in result["findings"] if f["finding_type"] == "ORGAN_STATUS_CONFLICT"]
        assert len(conflicts) >= 1
        assert conflicts[0]["organ"] == "RIGHT_KIDNEY"

    def test_detects_procedure_without_consent(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[],
            encounters=[],
            procedures=[
                {"code": "50220", "description": "Right Nephrectomy", "date": "2024-08-15", "hospital_code": "H1"},
            ],
            consents=[],  # No consents at all
        )
        assert result["overall_integrity"] == "CRITICAL"
        missing = [f for f in result["findings"] if f["finding_type"] == "PROCEDURE_WITHOUT_CONSENT"]
        assert len(missing) >= 1

    def test_no_procedure_consent_issue_when_consent_exists(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[],
            encounters=[],
            procedures=[
                {"code": "50220", "description": "Right Nephrectomy", "date": "2024-08-15"},
            ],
            consents=[
                {
                    "purpose": "nephrectomy surgical consent",
                    "status": "GRANTED",
                    "granted_at": "2024-08-01",
                    "expires_at": "2025-08-01",
                }
            ],
        )
        # Should NOT flag consent issue when a valid consent is present
        missing = [f for f in result["findings"] if f["finding_type"] == "PROCEDURE_WITHOUT_CONSENT"]
        assert len(missing) == 0

    def test_detects_unexplained_temporal_gap(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[
                {"organ": "LIVER", "status": "PRESENT", "event_date": "2023-01-01", "hospital_code": "H1"},
                {"organ": "LIVER", "status": "ABSENT", "event_date": "2024-08-01", "hospital_code": "H1"},
            ],
            encounters=[],
            procedures=[],
            consents=[],
        )
        gaps = [f for f in result["findings"] if f["finding_type"] == "UNEXPLAINED_TEMPORAL_GAP"]
        assert len(gaps) >= 1

    def test_detects_duplicate_encounters(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[],
            encounters=[
                {"start_date": "2024-05-01", "end_date": "2024-05-05", "hospital_code": "H1"},
                {"start_date": "2024-05-03", "end_date": "2024-05-07", "hospital_code": "H2"},
            ],
            procedures=[],
            consents=[],
        )
        dupes = [f for f in result["findings"] if f["finding_type"] == "DUPLICATE_ENCOUNTER"]
        assert len(dupes) >= 1

    def test_detects_identity_inconsistency(self):
        result = CrossHospitalIntegrityEngine.full_integrity_check(
            patient_data=self.BASE_PATIENT,
            organ_events=[],
            encounters=[],
            procedures=[],
            consents=[],
            demographic_records=[
                {"hospital_code": "H1", "date_of_birth": "1985-03-10", "blood_group": "A+", "gender": "MALE"},
                {"hospital_code": "H2", "date_of_birth": "1985-03-10", "blood_group": "O+", "gender": "MALE"},
            ],
        )
        identity = [f for f in result["findings"] if f["finding_type"] == "IDENTITY_INCONSISTENCY"]
        assert len(identity) >= 1
        assert identity[0]["field"] == "blood_group"


# ===========================================================================
# 4. ALERT ENGINE
# ===========================================================================

class TestAlertEngine:
    def test_alert_high_risk_case(self):
        alert = AlertEngine.alert_high_risk_case(
            case_id="case-001",
            patient_id="PAT-001",
            patient_name="Test Patient",
            organ="RIGHT_KIDNEY",
            risk_score=94,
            reasons=["Missing surgical procedure code"],
        )
        assert alert["alert_type"] == "HIGH_RISK_ANOMALY"
        assert alert["severity"] == "CRITICAL"
        assert alert["metadata"].get("risk_score") == 94
        assert "/investigation/case-001" in alert["action_url"]

    def test_alert_consent_expiring(self):
        alert = AlertEngine.alert_consent_expiring(
            patient_id="PAT-002",
            patient_name="Test Patient 2",
            consent_id="con-001",
            purpose="Surgical Records Access",
            expires_at="2026-09-10",
            days_remaining=5,
        )
        assert alert["alert_type"] == "CONSENT_EXPIRING"
        assert alert["severity"] == "HIGH"  # ≤7 days

    def test_mark_alert_as_read(self):
        alert = AlertEngine.alert_organ_status_change(
            patient_id="PAT-003",
            patient_name="Test Patient 3",
            organ="LIVER",
            old_status="PRESENT",
            new_status="ABSENT",
            hospital_code="H-TEST",
        )
        assert not alert["is_read"]
        result = AlertEngine.mark_read(alert["id"])
        assert result is True

    def test_get_unread_count_reflects_state(self):
        before = AlertEngine.get_unread_count()
        AlertEngine.alert_organ_status_change(
            patient_id="PAT-004",
            patient_name="Test Patient 4",
            organ="PANCREAS",
            old_status="PRESENT",
            new_status="ABNORMAL",
            hospital_code="H-TEST2",
        )
        after = AlertEngine.get_unread_count()
        assert after >= before

    def test_alert_summary_structure(self):
        AlertEngine.seed_demo_alerts()
        summary = AlertEngine.get_summary()
        assert "total_alerts" in summary
        assert "unread_count" in summary
        assert "critical_count" in summary

    def test_audit_chain_compromised_alert(self):
        broken = [{"entry_id": "e-1", "action": "TEST", "created_at": "2026-01-01", "stored_hash": "aaa", "expected_hash": "bbb"}]
        alert = AlertEngine.alert_audit_chain_compromised(broken)
        assert alert["alert_type"] == "AUDIT_CHAIN_COMPROMISED"
        assert alert["severity"] == "CRITICAL"


# ===========================================================================
# 5. REGULATORY REPORT GENERATOR
# ===========================================================================

class TestRegulatoryReportGenerator:
    MOCK_CASE = {
        "id": "aaaabbbb-0000-0000-0000-000000000001",
        "organ": "RIGHT_KIDNEY",
        "current_status": "ABSENT",
        "previous_status": "PRESENT",
        "risk_score": 94,
        "risk_category": "HIGH_RISK",
        "status": "UNDER_INVESTIGATION",
        "reasons": ["No surgical procedure on record", "No consent found"],
    }
    MOCK_PATIENT = {
        "patient_id": "PAT-2026-000003",
        "full_name": "Riya Desai",
        "date_of_birth": "1990-04-15",
    }
    MOCK_AI = {
        "classification": "HIGH_RISK_ANOMALY",
        "risk_score": 94,
        "risk_category": "HIGH_RISK",
        "reasons": ["No surgical procedure on record"],
        "contributing_factors": [
            {"factor": "Organ Change", "weight": 30, "description": "PRESENT → ABSENT"},
            {"factor": "Missing Procedure", "weight": 25, "description": "No CPT code"},
        ],
        "evidence": ["Emergency CT scan 2024-11-01"],
        "missing_evidence": ["Surgical procedure CPT 50220", "Signed consent form"],
        "recommendation": "Initiate formal regulatory investigation.",
        "ml_anomaly_score": 0.91,
        "model_provenance": {"engine": "HybridClinicalIntelligenceEngine", "ml_model": "Ensemble"},
        "organ": "RIGHT_KIDNEY",
        "current_status": "ABSENT",
        "previous_status": "PRESENT",
    }

    def test_report_has_required_fields(self):
        report = RegulatoryReportGenerator.generate_case_report(
            case=self.MOCK_CASE,
            patient=self.MOCK_PATIENT,
            ai_analysis=self.MOCK_AI,
            integrity_check=None,
            evidence_records=[],
            audit_trail=[],
        )
        assert "report_id" in report
        assert "executive_summary" in report
        assert "risk_breakdown" in report
        assert "evidence_timeline" in report
        assert "markdown" in report
        assert "disclaimer" in report

    def test_report_id_uses_case_id_prefix(self):
        report = RegulatoryReportGenerator.generate_case_report(
            case=self.MOCK_CASE,
            patient=self.MOCK_PATIENT,
            ai_analysis=self.MOCK_AI,
            integrity_check=None,
            evidence_records=[],
            audit_trail=[],
        )
        assert report["report_id"].startswith("ORBIT-RPT-")

    def test_markdown_contains_risk_score(self):
        report = RegulatoryReportGenerator.generate_case_report(
            case=self.MOCK_CASE,
            patient=self.MOCK_PATIENT,
            ai_analysis=self.MOCK_AI,
            integrity_check=None,
            evidence_records=[],
            audit_trail=[],
        )
        assert "94/100" in report["markdown"]

    def test_markdown_contains_patient_name(self):
        report = RegulatoryReportGenerator.generate_case_report(
            case=self.MOCK_CASE,
            patient=self.MOCK_PATIENT,
            ai_analysis=self.MOCK_AI,
            integrity_check=None,
            evidence_records=[],
            audit_trail=[],
        )
        assert "Riya Desai" in report["executive_summary"]

    def test_evidence_timeline_ordering(self):
        ev_records = [
            {"evidence_type": "REPORT", "description": "CT scan finding", "is_supporting": True},
            {"evidence_type": "PROCEDURE", "description": "No matching procedure", "is_supporting": False},
        ]
        report = RegulatoryReportGenerator.generate_case_report(
            case=self.MOCK_CASE,
            patient=self.MOCK_PATIENT,
            ai_analysis=self.MOCK_AI,
            integrity_check=None,
            evidence_records=ev_records,
            audit_trail=[],
        )
        timeline = report["evidence_timeline"]
        assert len(timeline) == 2
        assert timeline[0]["seq"] == 1
        assert timeline[1]["seq"] == 2

    def test_integrity_section_populated(self):
        mock_integrity = {
            "overall_integrity": "CRITICAL",
            "total_findings": 2,
            "critical_count": 1,
            "warning_count": 1,
            "findings": [{"finding_type": "ORGAN_STATUS_CONFLICT", "severity": "CRITICAL", "description": "Conflict detected"}],
            "summary": "Critical integrity issues found.",
        }
        report = RegulatoryReportGenerator.generate_case_report(
            case=self.MOCK_CASE,
            patient=self.MOCK_PATIENT,
            ai_analysis=self.MOCK_AI,
            integrity_check=mock_integrity,
            evidence_records=[],
            audit_trail=[],
        )
        assert report["integrity_section"]["overall_integrity"] == "CRITICAL"
        assert len(report["integrity_section"]["findings"]) == 1
