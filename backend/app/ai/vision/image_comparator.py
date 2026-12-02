"""
ORBIT Phase 4 — Organ Image Comparator (Research/Prototype Layer).

IMPORTANT DISCLAIMER:
  This is a RESEARCH PROTOTYPE, NOT a clinical diagnostic system.
  This module uses structural similarity (SSIM) to compare synthetic
  grayscale medical images for demonstration purposes only.

  Results must NEVER be used for:
  - Clinical diagnosis
  - Legal determinations
  - Confirming organ absence
  - Any production medical decision

  All outputs include: human_review_required = True

Uses OpenCV + scikit-image (SSIM) — no PyTorch/MONAI required.
Falls back gracefully if dependencies are unavailable.
"""
from __future__ import annotations

import datetime
import os
from typing import Any, Dict, Optional

PROTOTYPE_VERSION = "image_comparison_demo_v1.0"

# ---- Optional dependencies ----
try:
    import cv2
    import numpy as np
    _HAS_CV2 = True
except ImportError:
    _HAS_CV2 = False

try:
    from skimage.metrics import structural_similarity as ssim
    _HAS_SKIMAGE = True
except ImportError:
    _HAS_SKIMAGE = False

_IMAGE_AI_ENABLED = os.environ.get("ENABLE_IMAGE_AI", "true").lower() == "true"


class ImageComparator:
    """
    Research-grade organ image comparison using SSIM.
    Returns prototype confidence values — NOT clinical accuracy claims.
    """

    COMPARISON_RESULTS = {
        "CONSISTENT":               "Images are structurally similar — no significant visual difference detected.",
        "POTENTIAL_CHANGE":         "Potential visual difference detected — requires qualified radiology review.",
        "UNCERTAIN":                "Comparison is inconclusive — image quality or preprocessing may be insufficient.",
        "IMAGE_QUALITY_INSUFFICIENT": "One or both images have insufficient quality for comparison.",
        "NOT_AVAILABLE":            "Image comparison module not available (requires opencv-python and scikit-image).",
    }

    @classmethod
    def compare(
        cls,
        image_a_path: Optional[str] = None,
        image_b_path: Optional[str] = None,
        image_a_bytes: Optional[bytes] = None,
        image_b_bytes: Optional[bytes] = None,
        patient_id: str = "",
        organ: str = "",
        date_a: Optional[str] = None,
        date_b: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Compare two images and return a prototype comparison result.
        """
        if not _IMAGE_AI_ENABLED or not _HAS_CV2 or not _HAS_SKIMAGE:
            return cls._unavailable_result(patient_id, organ, date_a, date_b)

        try:
            img_a = cls._load_image(image_a_path, image_a_bytes)
            img_b = cls._load_image(image_b_path, image_b_bytes)

            if img_a is None or img_b is None:
                return cls._quality_insufficient(patient_id, organ, date_a, date_b)

            # Preprocess: resize to same size, grayscale
            target = (256, 256)
            gray_a = cv2.resize(cv2.cvtColor(img_a, cv2.COLOR_BGR2GRAY), target)
            gray_b = cv2.resize(cv2.cvtColor(img_b, cv2.COLOR_BGR2GRAY), target)

            # Check image quality (contrast)
            if gray_a.std() < 5 or gray_b.std() < 5:
                return cls._quality_insufficient(patient_id, organ, date_a, date_b)

            # SSIM comparison
            score, _ = ssim(gray_a, gray_b, full=True)
            score = float(score)

            return cls._build_result(score, patient_id, organ, date_a, date_b)

        except Exception as e:
            return {
                "comparison":           "UNCERTAIN",
                "confidence":           0.0,
                "human_review_required": True,
                "error":                str(e),
                "disclaimer":           cls._disclaimer(),
            }

    @classmethod
    def compare_synthetic(
        cls,
        patient_id: str,
        organ: str,
        scenario: str = "CONSISTENT",
        date_a: Optional[str] = None,
        date_b: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate a synthetic comparison result for demo scenarios.
        Used when no real images are available.
        """
        scenario_map = {
            "CONSISTENT":     (0.92, 0.88),
            "POTENTIAL_CHANGE": (0.61, 0.75),
            "UNCERTAIN":      (0.51, 0.50),
            "HIGH_RISK":      (0.45, 0.87),
        }
        ssim_score, confidence = scenario_map.get(scenario, (0.92, 0.88))
        result = cls._build_result(ssim_score, patient_id, organ, date_a, date_b)
        result["synthetic_scenario"] = scenario
        result["confidence"] = confidence
        return result

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @classmethod
    def _load_image(cls, path: Optional[str], data: Optional[bytes]):
        if data is not None:
            arr = np.frombuffer(data, np.uint8)
            return cv2.imdecode(arr, cv2.IMREAD_COLOR)
        if path is not None and os.path.exists(path):
            return cv2.imread(path)
        return None

    @classmethod
    def _build_result(
        cls, ssim_score: float, patient_id: str, organ: str,
        date_a: Optional[str], date_b: Optional[str]
    ) -> Dict:
        if ssim_score >= 0.85:
            comparison = "CONSISTENT"
            confidence = round(ssim_score, 3)
        elif ssim_score >= 0.60:
            comparison = "POTENTIAL_CHANGE"
            confidence = round(1.0 - ssim_score + 0.3, 3)
        else:
            comparison = "UNCERTAIN"
            confidence = round(ssim_score, 3)

        return {
            "patient_id":            patient_id,
            "organ":                 organ,
            "comparison":            comparison,
            "ssim_score":            round(ssim_score, 4),
            "confidence":            min(confidence, 1.0),
            "human_review_required": True,
            "description":           cls.COMPARISON_RESULTS.get(comparison, ""),
            "date_a":                date_a,
            "date_b":                date_b,
            "model_version":         PROTOTYPE_VERSION,
            "preprocessing":         "cv2_grayscale_256x256",
            "analysis_timestamp":    datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "disclaimer":            cls._disclaimer(),
        }

    @classmethod
    def _unavailable_result(cls, pid, organ, da, db) -> Dict:
        return {
            "patient_id": pid, "organ": organ,
            "comparison": "NOT_AVAILABLE", "confidence": 0.0,
            "human_review_required": True,
            "description": cls.COMPARISON_RESULTS["NOT_AVAILABLE"],
            "date_a": da, "date_b": db,
            "model_version": PROTOTYPE_VERSION,
            "disclaimer": cls._disclaimer(),
        }

    @classmethod
    def _quality_insufficient(cls, pid, organ, da, db) -> Dict:
        return {
            "patient_id": pid, "organ": organ,
            "comparison": "IMAGE_QUALITY_INSUFFICIENT", "confidence": 0.0,
            "human_review_required": True,
            "description": cls.COMPARISON_RESULTS["IMAGE_QUALITY_INSUFFICIENT"],
            "date_a": da, "date_b": db,
            "model_version": PROTOTYPE_VERSION,
            "disclaimer": cls._disclaimer(),
        }

    @classmethod
    def _disclaimer(cls) -> str:
        return (
            "RESEARCH PROTOTYPE ONLY. This image analysis is for demonstration purposes. "
            "Results do NOT constitute a medical diagnosis, are NOT clinically validated, "
            "and must ALWAYS be reviewed by a qualified radiologist. "
            "ORBIT AI does not confirm organ absence from imaging alone."
        )
