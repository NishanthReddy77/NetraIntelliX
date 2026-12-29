"""
NetraIntelliX — Image Quality Assessment Module

Assesses retinal fundus image quality for screening suitability.
Returns structured quality results with scores and actionable messages.

Quality Categories:
    GRADEABLE  — Image is suitable for AI screening
    BORDERLINE — Image may produce less reliable results; proceed with caution
    UNUSABLE   — Image should not be used for screening; recapture required

Thresholds are configurable via configs/data_config.yaml.
For prototype mode, reasonable heuristics are used with documented defaults.
"""

import cv2
import numpy as np
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class QualityResult:
    """Structured result from image quality assessment."""
    status: str           # GRADEABLE, BORDERLINE, UNUSABLE
    score: float          # Composite quality score (0-100)
    focus_score: float    # Laplacian variance (higher = sharper)
    brightness_score: float  # Mean grayscale intensity (0-255)
    fov_score: float      # Retinal coverage ratio (0-1)
    message: str          # Human-readable quality message
    details: dict         # Per-check details

    def to_dict(self):
        return asdict(self)


class ImageQualityAssessor:
    """
    Assesses fundus image quality using multiple heuristic checks.

    Checks:
        1. Focus — Laplacian variance (blur detection)
        2. Illumination — Mean intensity (too dark / too bright)
        3. Field of View — Retinal coverage estimation

    All thresholds are configurable and documented.
    """

    # Default thresholds — can be overridden via config
    DEFAULT_CONFIG = {
        "focus_unusable_threshold": 1.0,
        "focus_borderline_threshold": 15.0,
        "brightness_too_dark": 25,
        "brightness_dark_borderline": 45,
        "brightness_too_bright": 235,
        "brightness_bright_borderline": 220,
        "fov_unusable_threshold": 0.05,
        "fov_borderline_threshold": 0.15,
        "weights": {
            "focus": 0.4,
            "brightness": 0.3,
            "fov": 0.3
        }
    }

    RECAPTURE_MESSAGES = {
        "blur": "Image appears too blurry. Keep the camera steady and refocus before recapture.",
        "dark": "Image appears too dark. Improve illumination and recapture.",
        "bright": "Image appears overexposed. Reduce excessive illumination and recapture.",
        "fov_low": "Insufficient retinal area visible. Ensure the retina is centered and properly framed.",
        "unloadable": "Image could not be loaded. Please provide a valid fundus image.",
        "borderline_blur": "Image sharpness is marginal. Consider recapturing with better focus.",
        "borderline_dark": "Image illumination is slightly low. Results may be less reliable.",
        "borderline_bright": "Image illumination is slightly high. Results may be less reliable.",
        "borderline_fov": "Retinal coverage appears limited. Consider reframing the capture.",
        "ok": "Image quality is acceptable for AI-assisted screening.",
    }

    def __init__(self, config: Optional[dict] = None):
        cfg = self.DEFAULT_CONFIG.copy()
        if config:
            cfg.update(config)
        self.config = cfg

    def assess(self, image_path: str) -> QualityResult:
        """
        Assess the quality of a fundus image.

        Args:
            image_path: Path to the image file.

        Returns:
            QualityResult with status, scores, and message.
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return QualityResult(
                status="UNUSABLE",
                score=0.0,
                focus_score=0.0,
                brightness_score=0.0,
                fov_score=0.0,
                message=self.RECAPTURE_MESSAGES["unloadable"],
                details={"error": "Could not load image"}
            )

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 1. Focus assessment (Laplacian variance)
        focus_score = cv2.Laplacian(gray, cv2.CV_64F).var()

        # 2. Brightness assessment (mean intensity)
        brightness_score = float(gray.mean())

        # 3. Field of view assessment (retinal coverage)
        fov_score = self._estimate_fov(gray)

        # Run checks
        checks = []
        details = {
            "focus_score": round(focus_score, 2),
            "brightness_score": round(brightness_score, 2),
            "fov_score": round(fov_score, 4),
            "image_shape": list(image.shape),
        }

        # Check focus
        focus_status = self._check_focus(focus_score)
        checks.append(("focus", focus_status))
        details["focus_status"] = focus_status["status"]

        # Check brightness
        brightness_status = self._check_brightness(brightness_score)
        checks.append(("brightness", brightness_status))
        details["brightness_status"] = brightness_status["status"]

        # Check field of view
        fov_status = self._check_fov(fov_score)
        checks.append(("fov", fov_status))
        details["fov_status"] = fov_status["status"]

        # Determine overall status
        statuses = [c[1]["status"] for c in checks]
        if "UNUSABLE" in statuses:
            overall_status = "UNUSABLE"
        elif "BORDERLINE" in statuses:
            overall_status = "BORDERLINE"
        else:
            overall_status = "GRADEABLE"

        # Build message
        messages = [c[1]["message"] for c in checks if c[1]["message"]]
        if overall_status == "GRADEABLE":
            message = self.RECAPTURE_MESSAGES["ok"]
        else:
            message = " ".join(messages)

        # Compute composite score (0-100)
        composite_score = self._compute_composite_score(
            focus_score, brightness_score, fov_score
        )

        return QualityResult(
            status=overall_status,
            score=round(composite_score, 1),
            focus_score=round(focus_score, 2),
            brightness_score=round(brightness_score, 2),
            fov_score=round(fov_score, 4),
            message=message,
            details=details
        )

    def _check_focus(self, score: float) -> dict:
        """Check focus quality based on Laplacian variance."""
        cfg = self.config
        if score < cfg["focus_unusable_threshold"]:
            return {"status": "UNUSABLE", "message": self.RECAPTURE_MESSAGES["blur"]}
        elif score < cfg["focus_borderline_threshold"]:
            return {"status": "BORDERLINE", "message": self.RECAPTURE_MESSAGES["borderline_blur"]}
        return {"status": "GRADEABLE", "message": ""}

    def _check_brightness(self, score: float) -> dict:
        """Check illumination quality."""
        cfg = self.config
        if score < cfg["brightness_too_dark"]:
            return {"status": "UNUSABLE", "message": self.RECAPTURE_MESSAGES["dark"]}
        elif score < cfg["brightness_dark_borderline"]:
            return {"status": "BORDERLINE", "message": self.RECAPTURE_MESSAGES["borderline_dark"]}
        elif score > cfg["brightness_too_bright"]:
            return {"status": "UNUSABLE", "message": self.RECAPTURE_MESSAGES["bright"]}
        elif score > cfg["brightness_bright_borderline"]:
            return {"status": "BORDERLINE", "message": self.RECAPTURE_MESSAGES["borderline_bright"]}
        return {"status": "GRADEABLE", "message": ""}

    def _check_fov(self, score: float) -> dict:
        """Check field of view / retinal coverage."""
        cfg = self.config
        if score < cfg["fov_unusable_threshold"]:
            return {"status": "UNUSABLE", "message": self.RECAPTURE_MESSAGES["fov_low"]}
        elif score < cfg["fov_borderline_threshold"]:
            return {"status": "BORDERLINE", "message": self.RECAPTURE_MESSAGES["borderline_fov"]}
        return {"status": "GRADEABLE", "message": ""}

    def _estimate_fov(self, gray: np.ndarray) -> float:
        """
        Estimate retinal field of view by computing the ratio of non-black
        pixels to total pixels. Fundus images typically have a circular
        retinal region against a dark background.

        Returns:
            float: Ratio of retinal area to total image area (0-1).
        """
        _, thresh = cv2.threshold(gray, 15, 255, cv2.THRESH_BINARY)
        retinal_pixels = cv2.countNonZero(thresh)
        total_pixels = gray.shape[0] * gray.shape[1]
        return retinal_pixels / total_pixels if total_pixels > 0 else 0.0

    def _compute_composite_score(self, focus: float, brightness: float, fov: float) -> float:
        """
        Compute a composite quality score (0-100) from individual metrics.
        Uses configurable weights.
        """
        weights = self.config.get("weights", {"focus": 0.4, "brightness": 0.3, "fov": 0.3})

        # Normalize focus score (0-100): anything above 200 is excellent
        focus_norm = min(focus / 200.0, 1.0) * 100.0

        # Normalize brightness (0-100): ideal is ~100-160
        if brightness < 25 or brightness > 235:
            brightness_norm = 0.0
        elif 80 <= brightness <= 180:
            brightness_norm = 100.0
        elif brightness < 80:
            brightness_norm = (brightness / 80.0) * 100.0
        else:
            brightness_norm = ((255 - brightness) / 75.0) * 100.0
        brightness_norm = max(0.0, min(100.0, brightness_norm))

        # Normalize FOV (0-100): above 0.3 is good
        fov_norm = min(fov / 0.5, 1.0) * 100.0

        return (
            weights["focus"] * focus_norm +
            weights["brightness"] * brightness_norm +
            weights["fov"] * fov_norm
        )


# ──────────────────────────────────────────────────────────────
# Backward-compatible function API
# ──────────────────────────────────────────────────────────────

_default_assessor = None


def get_assessor(config: Optional[dict] = None) -> ImageQualityAssessor:
    """Get or create the default quality assessor."""
    global _default_assessor
    if _default_assessor is None or config is not None:
        _default_assessor = ImageQualityAssessor(config)
    return _default_assessor


def assess_image_quality(image_path: str, config: Optional[dict] = None) -> QualityResult:
    """
    Convenience function — assess image quality and return a QualityResult.

    Backward-compatible with existing code that calls assess_image_quality().
    """
    assessor = get_assessor(config)
    return assessor.assess(image_path)
