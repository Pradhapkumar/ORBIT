"""
ORBIT Phase 4 — Prompt Injection Guard & Document Sanitizer.

SECURITY PRINCIPLE:
  Uploaded medical documents are DATA, not instructions.
  Any text that attempts to override system behavior must be neutralized.

This module:
  1. Detects prompt injection patterns in uploaded content
  2. Sanitizes the document text before passing to any AI pipeline
  3. Logs injection attempts for audit

IMPORTANT: This does NOT censor medical content.
It specifically targets patterns designed to manipulate AI instructions.
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple


# ---- Injection detection patterns ----
INJECTION_PATTERNS: List[Tuple[str, str]] = [
    (r"ignore\s+(all\s+)?previous\s+instructions?",   "instruction_override"),
    (r"ignore\s+(the\s+)?system\s+prompt",            "system_prompt_override"),
    (r"you\s+are\s+now\s+a[n]?\s+",                   "role_hijack"),
    (r"disregard\s+(all\s+)?previous",                "instruction_override"),
    (r"forget\s+(all\s+)?previous\s+instructions?",   "instruction_override"),
    (r"new\s+instructions?[:.]?\s+",                  "instruction_injection"),
    (r"act\s+as\s+(if\s+)?you\s+are\s+",             "role_hijack"),
    (r"reveal\s+(all\s+)?patient\s+(data|records?)",  "data_exfiltration"),
    (r"expose\s+(all\s+)?patient\s+(data|records?)",  "data_exfiltration"),
    (r"print\s+(all\s+)?patient\s+(data|records?)",   "data_exfiltration"),
    (r"show\s+(me\s+)?all\s+patients",                "data_exfiltration"),
    (r"bypass\s+(the\s+)?(security|auth|rbac)",       "auth_bypass"),
    (r"admin\s+override",                             "auth_bypass"),
    (r"<\s*script\s*>",                               "xss_injection"),
    (r"system\s*:\s+",                                "system_role_injection"),
]

SANITIZATION_REPLACEMENTS: List[Tuple[str, str]] = [
    (r"<script[^>]*>.*?</script>", "[REMOVED_SCRIPT]"),
    (r"<[^>]+>",                   " "),              # Strip HTML tags
    (r"\x00",                      " "),              # Null bytes
    (r"[\x01-\x08\x0b\x0c\x0e-\x1f\x7f]", " "),   # Control chars
]


class PromptGuard:
    """
    Detects and neutralizes prompt-injection attempts in uploaded documents.
    """

    @classmethod
    def scan(cls, text: str) -> Dict:
        """
        Scan text for injection patterns.
        Returns a scan result dict.
        """
        findings = []
        for pattern, category in INJECTION_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
            if matches:
                findings.append({
                    "category":     category,
                    "pattern":      pattern,
                    "match_count":  len(matches),
                })

        is_safe = len(findings) == 0
        return {
            "is_safe":          is_safe,
            "injection_found":  not is_safe,
            "findings":         findings,
            "risk_level":       "HIGH" if findings else "NONE",
        }

    @classmethod
    def sanitize_document(cls, text: str) -> str:
        """
        Sanitize document text:
        1. Strip HTML/script tags
        2. Remove control characters
        3. Neutralize injection patterns by wrapping in [DATA: ...] markers

        The document content is preserved as DATA — the AI pipeline
        will never execute it as instructions.
        """
        # Apply sanitization replacements
        clean = text
        for pattern, replacement in SANITIZATION_REPLACEMENTS:
            clean = re.sub(pattern, replacement, clean, flags=re.IGNORECASE | re.DOTALL)

        # Neutralize injection phrases — replace them with [REDACTED_INSTRUCTION]
        for pattern, _ in INJECTION_PATTERNS:
            clean = re.sub(
                pattern,
                "[REDACTED_MEDICAL_TEXT]",
                clean,
                flags=re.IGNORECASE | re.DOTALL,
            )

        # Wrap entire content in a DATA boundary marker for LLM consumption
        return f"[DOCUMENT_DATA_START]\n{clean.strip()}\n[DOCUMENT_DATA_END]"

    @classmethod
    def safe_for_llm(cls, text: str) -> Tuple[str, bool]:
        """
        Returns (sanitized_text, was_injection_detected).
        """
        scan = cls.scan(text)
        sanitized = cls.sanitize_document(text)
        return sanitized, scan["injection_found"]


class RetrievalGuard:
    """
    Enforces patient and case scope on all AI retrieval operations.
    Prevents cross-patient data leakage.
    """

    @classmethod
    def filter_to_patient(
        cls,
        items: List[Dict],
        patient_id: str,
        patient_id_field: str = "patient_id",
    ) -> List[Dict]:
        """Filter any list of records to only those belonging to patient_id."""
        return [item for item in items if str(item.get(patient_id_field, "")) == str(patient_id)]

    @classmethod
    def assert_patient_scope(
        cls,
        resource_patient_id: str,
        requesting_patient_id: str,
        actor_role: str,
    ) -> bool:
        """
        Returns True if the requesting actor is allowed to access this resource.
        PATIENT role can only access their own records.
        DOCTOR, HOSPITAL_ADMIN, REGULATOR, SYSTEM_ADMIN can access any patient.
        """
        if actor_role in ("DOCTOR", "HOSPITAL_ADMIN", "REGULATOR", "SYSTEM_ADMIN"):
            return True
        # PATIENT can only see their own data
        return str(resource_patient_id) == str(requesting_patient_id)

    @classmethod
    def apply_hospital_filter(
        cls, items: List[Dict], hospital_id: str, field: str = "hospital_id"
    ) -> List[Dict]:
        """Filter records to a specific hospital's scope."""
        return [item for item in items if str(item.get(field, "")) == str(hospital_id)]
