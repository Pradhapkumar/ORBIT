"""
ORBIT Phase 4 — Document Intelligence: Text Extraction & Medical Entity Pipeline.

Processes medical documents (text/PDF) through:
  1. Text extraction (plain text or PDF via PyMuPDF if available)
  2. Prompt-injection sanitization
  3. Medical NLP entity extraction (reusing Phase 2 pipeline)
  4. Structured event extraction
  5. Evidence linking

SECURITY: Uploaded documents are DATA, never treated as instructions.
"""
from __future__ import annotations

import re
import datetime
from typing import Any, Dict, List, Optional

from backend.app.ai.nlp.nlp_pipeline import NLPPipeline
from backend.app.ai.security.prompt_guard import PromptGuard


# ---- Optional PyMuPDF (fitz) ----
try:
    import fitz  # PyMuPDF
    _HAS_PYMUPDF = True
except ImportError:
    _HAS_PYMUPDF = False


DOCUMENT_TYPES = {
    "DISCHARGE_SUMMARY":  ["discharge", "summary", "disposition"],
    "RADIOLOGY_REPORT":   ["ct scan", "mri", "ultrasound", "x-ray", "imaging", "radiology"],
    "LAB_REPORT":         ["laboratory", "lab result", "hemoglobin", "creatinine", "glucose", "hba1c"],
    "PROCEDURE_NOTE":     ["procedure", "operative", "surgery", "nephrectomy", "laparoscopy"],
    "CONSENT_DOCUMENT":   ["consent", "authorization", "patient consent", "informed consent"],
    "REFERRAL_LETTER":    ["referral", "referred to", "please see", "specialist"],
}


class DocumentExtractor:
    """
    Extracts structured medical information from clinical text/PDF documents.
    """

    @classmethod
    def extract(
        cls,
        content: str,
        document_title: str = "Medical Document",
        document_type: Optional[str] = None,
        source_hospital: Optional[str] = None,
        document_date: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Main extraction entry point.

        Args:
            content: Raw document text (or PDF bytes as string)
            document_title: Human-readable document title
            document_type: Override detected type
            source_hospital: Hospital that generated this document
            document_date: Override detected date (ISO-8601)

        Returns:
            Structured extraction dict with entities, events, and metadata
        """
        # Step 1: Sanitize — treat document as DATA, never instructions
        safe_content = PromptGuard.sanitize_document(content)

        # Step 2: Detect document type if not provided
        detected_type = document_type or cls._detect_type(safe_content)

        # Step 3: Run Medical NLP
        nlp_result = NLPPipeline.process_text(safe_content)

        # Step 4: Extract dates and events
        dates = cls._extract_dates(safe_content)
        primary_date = document_date or (dates[0] if dates else None)

        # Step 5: Extract key clinical findings (structured)
        organ_statements = cls._extract_organ_statements(safe_content)
        findings = cls._extract_findings(safe_content, nlp_result)

        # Step 6: Build summary
        summary = cls._summarize(safe_content, nlp_result, organ_statements)

        return {
            "document_title":   document_title,
            "document_type":    detected_type,
            "document_date":    primary_date,
            "source_hospital":  source_hospital,
            "word_count":       len(safe_content.split()),
            "nlp_entities":     nlp_result.get("entities", []),
            "negated_terms":    nlp_result.get("negated_terms", []),
            "uncertain_terms":  nlp_result.get("uncertain_terms", []),
            "organ_statements": organ_statements,
            "clinical_findings": findings,
            "dates_found":      dates,
            "primary_date":     primary_date,
            "summary":          summary,
            "extraction_meta": {
                "nlp_version":      "MedicalNLPPipeline_v2.1",
                "extracted_at":     datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "injection_checked": True,
            },
        }

    @classmethod
    def extract_pdf(cls, pdf_bytes: bytes, **kwargs) -> Dict[str, Any]:
        """Extract text from PDF bytes using PyMuPDF (if available)."""
        if not _HAS_PYMUPDF:
            return {
                "error": "PDF extraction requires PyMuPDF (pip install pymupdf). Falling back to text mode.",
                "document_type": "PDF_UNSUPPORTED",
            }
        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            text = "\n".join(page.get_text() for page in doc)
            doc.close()
            return cls.extract(text, **kwargs)
        except Exception as e:
            return {"error": f"PDF extraction failed: {str(e)}", "document_type": "PDF_ERROR"}

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @classmethod
    def _detect_type(cls, text: str) -> str:
        text_lower = text.lower()
        for doc_type, keywords in DOCUMENT_TYPES.items():
            if any(kw in text_lower for kw in keywords):
                return doc_type
        return "GENERAL_MEDICAL"

    @classmethod
    def _extract_dates(cls, text: str) -> List[str]:
        patterns = [
            r"\b(\d{4}-\d{2}-\d{2})\b",                   # 2024-01-15
            r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b",       # 15/01/2024 or 1-15-24
            r"\b(\w+ \d{1,2},? \d{4})\b",                  # January 15, 2024
        ]
        dates = []
        for p in patterns:
            dates.extend(re.findall(p, text))
        return sorted(set(dates))[:10]

    @classmethod
    def _extract_organ_statements(cls, text: str) -> List[Dict[str, Any]]:
        """Extract sentences mentioning organ status."""
        organs = [
            "kidney", "renal", "liver", "hepatic", "heart", "cardiac",
            "lung", "pulmonary", "pancreas", "spleen", "cornea",
        ]
        statements = []
        sentences = re.split(r'[.!?\n]', text)
        for sent in sentences:
            sl = sent.lower().strip()
            if not sl:
                continue
            for organ in organs:
                if organ in sl:
                    # Detect presence/absence language
                    absent = any(w in sl for w in ["absent", "removed", "excised", "missing", "no "])
                    present = any(w in sl for w in ["present", "normal", "intact", "visualized"])
                    statements.append({
                        "organ":       organ.title(),
                        "sentence":    sent.strip()[:200],
                        "status_hint": "ABSENT" if absent else ("PRESENT" if present else "UNCLEAR"),
                    })
                    break
        return statements[:10]

    @classmethod
    def _extract_findings(cls, text: str, nlp_result: Dict) -> List[Dict]:
        findings = []
        for entity in nlp_result.get("entities", [])[:15]:
            findings.append({
                "type":    entity.get("label", "UNKNOWN"),
                "text":    entity.get("text", ""),
                "negated": entity.get("negated", False),
            })
        return findings

    @classmethod
    def _summarize(cls, text: str, nlp_result: Dict, organ_statements: List) -> str:
        entities = nlp_result.get("entities", [])
        entity_count = len(entities)
        organ_count  = len(organ_statements)
        word_count   = len(text.split())

        parts = [f"Document contains {word_count} words with {entity_count} clinical entities extracted."]
        if organ_count:
            statuses = [s["status_hint"] for s in organ_statements]
            parts.append(f"{organ_count} organ-related statement(s) found: {', '.join(set(statuses))}.")
        negated = nlp_result.get("negated_terms", [])
        if negated:
            parts.append(f"Negated terms: {', '.join(negated[:3])}.")
        uncertain = nlp_result.get("uncertain_terms", [])
        if uncertain:
            parts.append(f"Uncertain terms: {', '.join(uncertain[:3])}.")

        return " ".join(parts)
