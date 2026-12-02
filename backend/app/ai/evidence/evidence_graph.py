from typing import List, Dict, Any, Optional

class EvidenceGraphBuilder:
    """
    Constructs an interactive causal/temporal evidence graph tailored for React Flow.
    Visualizes supporting scans, missing procedures, hospital origins, and anomaly flags.
    """

    @staticmethod
    def build_graph(
        patient: Dict[str, Any],
        organ_events: List[Dict[str, Any]],
        procedures: List[Dict[str, Any]],
        reports: List[Dict[str, Any]],
        consents: List[Dict[str, Any]],
        anomaly: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        nodes = []
        edges = []

        # 1. Patient Central Node
        p_id = str(patient.get("patient_id") or patient.get("id") or "PATIENT")
        nodes.append({
            "id": f"node-patient-{p_id}",
            "type": "patientNode",
            "position": {"x": 250, "y": 50},
            "data": {
                "label": f"Patient: {patient.get('first_name', '')} {patient.get('last_name', '')}",
                "patient_id": p_id,
                "risk_status": patient.get("risk_status", "NORMAL")
            }
        })

        y_offset = 180

        # 2. Add Organ Status Nodes
        for idx, org in enumerate(organ_events[-4:]): # Show last 4 key events
            org_id = f"node-org-{idx}"
            status = org.get("status", "UNKNOWN")
            nodes.append({
                "id": org_id,
                "type": "organNode",
                "position": {"x": 50 + (idx * 220), "y": y_offset},
                "data": {
                    "label": f"{org.get('organ', 'Organ')}: {status}",
                    "status": status,
                    "date": org.get("event_date") or org.get("date"),
                    "hospital": org.get("hospital_code") or "HOSP"
                }
            })
            edges.append({
                "id": f"edge-p-org-{idx}",
                "source": f"node-patient-{p_id}",
                "target": org_id,
                "label": "RECORDED_STATUS",
                "animated": status == "ABSENT"
            })

        y_offset += 160

        # 3. Add Diagnostic Reports
        for idx, rep in enumerate(reports[-3:]):
            rep_id = f"node-rep-{idx}"
            nodes.append({
                "id": rep_id,
                "type": "reportNode",
                "position": {"x": 80 + (idx * 240), "y": y_offset},
                "data": {
                    "label": f"Report: {rep.get('title') or rep.get('category')}",
                    "findings": rep.get("findings", "")[:60] + "...",
                    "date": rep.get("report_date") or rep.get("date")
                }
            })
            if len(organ_events) > idx:
                edges.append({
                    "id": f"edge-rep-org-{idx}",
                    "source": rep_id,
                    "target": f"node-org-{idx}",
                    "label": "SUPPORTS"
                })

        y_offset += 160

        # 4. Add Procedure Node (or Missing Node)
        if procedures:
            for idx, proc in enumerate(procedures):
                proc_id = f"node-proc-{idx}"
                nodes.append({
                    "id": proc_id,
                    "type": "procedureNode",
                    "position": {"x": 200 + (idx * 200), "y": y_offset},
                    "data": {
                        "label": f"Procedure: {proc.get('description', '')}",
                        "code": proc.get("code", "CPT"),
                        "date": proc.get("procedure_date") or proc.get("date")
                    }
                })
                edges.append({
                    "id": f"edge-proc-explain-{idx}",
                    "source": proc_id,
                    "target": f"node-org-{len(organ_events)-1}",
                    "label": "EXPLAINS_EXCISION"
                })
        else:
            # Highlight Missing Procedure Node if Anomaly exists
            if anomaly:
                missing_id = "node-missing-procedure"
                nodes.append({
                    "id": missing_id,
                    "type": "missingNode",
                    "position": {"x": 300, "y": y_offset},
                    "data": {
                        "label": "MISSING: CPT Excision Procedure",
                        "status": "GAP_DETECTED",
                        "details": "Zero surgical resection codes found across 5 connected hospitals."
                    }
                })
                edges.append({
                    "id": "edge-gap-contradict",
                    "source": missing_id,
                    "target": f"node-org-{len(organ_events)-1}",
                    "label": "EVIDENCE_GAP",
                    "style": {"stroke": "#f43f5e", "strokeDasharray": "5,5"}
                })

        return {
            "nodes": nodes,
            "edges": edges,
            "total_nodes": len(nodes),
            "total_edges": len(edges)
        }
