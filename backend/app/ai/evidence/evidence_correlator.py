from typing import List, Dict, Any, Optional

class EvidenceCorrelator:
    """
    Correlates organ state transitions with procedural interventions,
    diagnostic imaging reports, surgical consents, and clinical notes.
    """

    @staticmethod
    def correlate_transition_with_evidence(
        transition: Dict[str, Any],
        procedures: List[Dict[str, Any]],
        reports: List[Dict[str, Any]],
        consents: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        organ = transition.get("organ", "")
        old_status = transition.get("previous_status", "")
        new_status = transition.get("current_status", "")
        trans_date = transition.get("current_date", "")

        supporting_procedures = []
        contradictory_evidence = []
        supporting_reports = []
        matching_consents = []

        # 1. Match Procedures
        for proc in procedures:
            proc_code = str(proc.get("code", ""))
            proc_desc = str(proc.get("description", "")).lower()
            proc_date = str(proc.get("procedure_date", "") or proc.get("date", ""))[:10]

            if ("nephrectomy" in proc_desc or "50220" in proc_code) and ("KIDNEY" in organ):
                supporting_procedures.append({
                    "evidence_id": proc.get("id"),
                    "type": "PROCEDURE",
                    "code": proc_code,
                    "description": proc.get("description"),
                    "date": proc_date,
                    "relation": "EXPLAINS"
                })

        # 2. Match Reports
        for rep in reports:
            rep_title = str(rep.get("title", "")).lower()
            rep_findings = str(rep.get("findings", "")).lower()
            rep_date = str(rep.get("report_date", "") or rep.get("date", ""))[:10]

            if ("absent" in rep_findings or "resection" in rep_findings) and ("KIDNEY" in organ):
                supporting_reports.append({
                    "evidence_id": rep.get("id"),
                    "type": "REPORT",
                    "title": rep.get("title"),
                    "findings": rep.get("findings"),
                    "date": rep_date,
                    "relation": "SUPPORTS"
                })

        # 3. Match Consents
        for c in consents:
            c_purpose = str(c.get("purpose", "")).lower()
            c_status = c.get("status")

            if ("nephrectomy" in c_purpose or "surgery" in c_purpose or "surgical" in c_purpose) and c_status == "GRANTED":
                matching_consents.append({
                    "evidence_id": c.get("id"),
                    "type": "CONSENT",
                    "purpose": c.get("purpose"),
                    "status": c.get("status"),
                    "relation": "AUTHORIZES"
                })

        # Determine explanation state
        is_explained = (
            len(supporting_procedures) > 0 and
            len(matching_consents) > 0
        )

        return {
            "organ": organ,
            "transition": f"{old_status} -> {new_status}",
            "is_explained": is_explained,
            "supporting_procedures": supporting_procedures,
            "supporting_reports": supporting_reports,
            "matching_consents": matching_consents,
            "contradictory_evidence": contradictory_evidence
        }
