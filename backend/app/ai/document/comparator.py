"""
ORBIT Phase 4 — Document Version Comparator.

Compares two versions of a medical document and classifies changes.

IMPORTANT:
  Textual differences ≠ clinical differences.
  All comparisons are presented as "potential changes requiring human review."
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Set


# Change classification levels
class ChangeClassification:
    NO_MEANINGFUL_CHANGE = "NO_MEANINGFUL_CHANGE"
    EXPECTED_CHANGE      = "EXPECTED_CHANGE"
    SIGNIFICANT_CHANGE   = "SIGNIFICANT_CHANGE"
    CONFLICT             = "CONFLICT"
    UNCERTAIN            = "UNCERTAIN"


CONFLICT_PATTERNS = [
    (r"\bkidney\s+(present|absent|removed)\b",     "Kidney status statement"),
    (r"\brenal\s+(present|absent|removed|function)\b", "Renal status statement"),
    (r"\bliver\s+(present|absent|normal|enlarged)\b",  "Liver status statement"),
    (r"\bnephrectomy\b",                            "Nephrectomy mention"),
    (r"\bno\s+(surgery|procedure|nephrectomy)\b",  "Procedure negation"),
    (r"\bprocedure\s+(performed|completed|not\s+performed)\b", "Procedure status"),
    (r"\bconsent\s+(signed|obtained|not\s+obtained)\b", "Consent status"),
]


class DocumentComparator:
    """
    Compares two versions of a clinical document.
    """

    @classmethod
    def compare(
        cls,
        doc_a: Dict[str, Any],  # result from DocumentExtractor.extract()
        doc_b: Dict[str, Any],
        label_a: str = "Previous Version",
        label_b: str = "Current Version",
    ) -> Dict[str, Any]:
        """
        Compare two document extraction results.

        Returns a structured diff with change classification.
        """
        # Entity-level diff
        entities_a = {e["text"].lower() for e in doc_a.get("nlp_entities", [])}
        entities_b = {e["text"].lower() for e in doc_b.get("nlp_entities", [])}

        added_entities   = sorted(entities_b - entities_a)
        removed_entities = sorted(entities_a - entities_b)
        common_entities  = sorted(entities_a & entities_b)

        # Organ statement diff
        organs_a = {s["organ"]: s["status_hint"] for s in doc_a.get("organ_statements", [])}
        organs_b = {s["organ"]: s["status_hint"] for s in doc_b.get("organ_statements", [])}

        organ_changes = []
        for organ in set(organs_a) | set(organs_b):
            s_a = organs_a.get(organ, "NOT_MENTIONED")
            s_b = organs_b.get(organ, "NOT_MENTIONED")
            if s_a != s_b:
                organ_changes.append({
                    "organ":         organ,
                    "previous":      s_a,
                    "current":       s_b,
                    "significance":  cls._organ_significance(s_a, s_b),
                })

        # Date changes
        dates_a = set(doc_a.get("dates_found", []))
        dates_b = set(doc_b.get("dates_found", []))
        added_dates   = sorted(dates_b - dates_a)
        removed_dates = sorted(dates_a - dates_b)

        # Conflict detection
        conflicts = cls._detect_conflicts(doc_a, doc_b)

        # Overall classification
        classification = cls._classify(
            organ_changes=organ_changes,
            added_entities=added_entities,
            removed_entities=removed_entities,
            conflicts=conflicts,
        )

        return {
            "label_a":            label_a,
            "label_b":            label_b,
            "classification":     classification,
            "organ_changes":      organ_changes,
            "added_entities":     added_entities[:20],
            "removed_entities":   removed_entities[:20],
            "common_entities":    common_entities[:10],
            "added_dates":        added_dates,
            "removed_dates":      removed_dates,
            "conflicts":          conflicts,
            "summary":            cls._build_summary(
                classification, organ_changes, added_entities, removed_entities, conflicts
            ),
            "disclaimer": (
                "Document comparison identifies textual differences only. "
                "Textual differences do not necessarily represent clinical changes. "
                "All comparisons require qualified human review."
            ),
        }

    @classmethod
    def _organ_significance(cls, prev: str, curr: str) -> str:
        if {prev, curr} >= {"PRESENT", "ABSENT"}:
            return "HIGH"
        if "UNCLEAR" in (prev, curr):
            return "MEDIUM"
        return "LOW"

    @classmethod
    def _detect_conflicts(
        cls, doc_a: Dict, doc_b: Dict
    ) -> List[Dict[str, str]]:
        """Detect conflicting clinical statements between documents."""
        conflicts = []
        text_a = (doc_a.get("summary", "") + " ".join(
            s.get("sentence", "") for s in doc_a.get("organ_statements", [])
        )).lower()
        text_b = (doc_b.get("summary", "") + " ".join(
            s.get("sentence", "") for s in doc_b.get("organ_statements", [])
        )).lower()

        for pattern, label in CONFLICT_PATTERNS:
            matches_a = set(re.findall(pattern, text_a, re.IGNORECASE))
            matches_b = set(re.findall(pattern, text_b, re.IGNORECASE))
            if matches_a and matches_b and matches_a != matches_b:
                conflicts.append({
                    "category":   label,
                    "in_doc_a":   ", ".join(matches_a),
                    "in_doc_b":   ", ".join(matches_b),
                    "severity":   "HIGH" if "kidney" in label.lower() or "nephrectomy" in label.lower() else "MEDIUM",
                })

        return conflicts

    @classmethod
    def _classify(
        cls,
        organ_changes: List,
        added_entities: List,
        removed_entities: List,
        conflicts: List,
    ) -> str:
        if conflicts:
            return ChangeClassification.CONFLICT
        high_organ = any(c["significance"] == "HIGH" for c in organ_changes)
        if high_organ:
            return ChangeClassification.SIGNIFICANT_CHANGE
        if not added_entities and not removed_entities and not organ_changes:
            return ChangeClassification.NO_MEANINGFUL_CHANGE
        if len(added_entities) + len(removed_entities) <= 3:
            return ChangeClassification.EXPECTED_CHANGE
        return ChangeClassification.UNCERTAIN

    @classmethod
    def _build_summary(
        cls,
        classification: str,
        organ_changes: List,
        added: List,
        removed: List,
        conflicts: List,
    ) -> str:
        parts = [f"Comparison result: {classification.replace('_', ' ')}."]
        if organ_changes:
            parts.append(f"{len(organ_changes)} organ status statement change(s) detected.")
        if conflicts:
            parts.append(f"{len(conflicts)} conflicting clinical statement(s) found.")
        if added:
            parts.append(f"{len(added)} new entity mention(s) in current document.")
        if removed:
            parts.append(f"{len(removed)} entity mention(s) absent in current document.")
        parts.append("All differences require qualified clinical review.")
        return " ".join(parts)
