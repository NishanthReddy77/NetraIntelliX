"""
NetraIntelliX — Unified Screening Pipeline

Orchestrates the complete screening workflow:
    Fundus Image → Quality Assessment → Preprocessing → Classification →
    Referable DR → Confidence → Grad-CAM → Lesion Evidence → Report

No subprocess calls. All modules called as direct Python functions.
Returns a structured ScreeningResult object.
"""

import os
import uuid
import json
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from quality.quality_assessment import ImageQualityAssessor, QualityResult
from classification.classifier import DRClassifier, PredictionResult
from explainability.gradcam_generator import GradCAMGenerator, GradCAMResult
from lesions.lesion_analysis import RetinalAnalyzer, RetinalAnalysisResult


@dataclass
class ScreeningResult:
    """Complete structured result from the screening pipeline."""
    screening_id: str
    image_id: str
    timestamp: str
    image_path: str

    # Quality
    quality: Optional[Dict[str, Any]] = None

    # Prediction (only if quality passed)
    prediction: Optional[Dict[str, Any]] = None

    # Explainability
    explainability: Optional[Dict[str, Any]] = None

    # Lesion evidence
    lesion_evidence: Optional[Dict[str, Any]] = None

    # Review status
    review: Dict[str, Any] = field(default_factory=lambda: {
        "status": "PENDING",
        "reviewer": None,
        "comments": None,
        "reviewed_at": None,
        "override_level": None,
    })

    # Pipeline status
    status: str = "COMPLETED"  # COMPLETED, REJECTED, ERROR
    error_message: Optional[str] = None

    def to_dict(self):
        return asdict(self)

    def to_json(self, indent=2):
        return json.dumps(self.to_dict(), indent=indent, default=str)


class ScreeningPipeline:
    """
    Unified screening pipeline that orchestrates all modules.

    Usage:
        pipeline = ScreeningPipeline("models/netraintellix_resnet18.pth")
        result = pipeline.screen("path/to/fundus.png")
        print(result.to_json())
    """

    def __init__(self, model_path: str,
                 results_dir: str = "results",
                 quality_config: Optional[dict] = None):
        """
        Initialize the screening pipeline.

        Args:
            model_path: Path to the trained model checkpoint.
            results_dir: Directory for output files.
            quality_config: Optional quality assessment configuration.
        """
        self.model_path = model_path
        self.results_dir = results_dir
        self.quality_config = quality_config

        # Lazy initialization — modules loaded on first use
        self._classifier = None
        self._gradcam_gen = None
        self._quality_assessor = None
        self._retinal_analyzer = None

    @property
    def classifier(self) -> DRClassifier:
        if self._classifier is None:
            self._classifier = DRClassifier(self.model_path)
        return self._classifier

    @property
    def gradcam_generator(self) -> GradCAMGenerator:
        if self._gradcam_gen is None:
            self._gradcam_gen = GradCAMGenerator(
                self.classifier.get_model(),
                self.classifier.get_device()
            )
        return self._gradcam_gen

    @property
    def quality_assessor(self) -> ImageQualityAssessor:
        if self._quality_assessor is None:
            self._quality_assessor = ImageQualityAssessor(self.quality_config)
        return self._quality_assessor

    @property
    def retinal_analyzer(self) -> RetinalAnalyzer:
        if self._retinal_analyzer is None:
            self._retinal_analyzer = RetinalAnalyzer()
        return self._retinal_analyzer

    def screen(self, image_path: str,
               screening_id: Optional[str] = None,
               skip_lesion_analysis: bool = False) -> ScreeningResult:
        """
        Run the complete screening pipeline on a fundus image.

        Args:
            image_path: Path to the input fundus image.
            screening_id: Optional unique screening ID. Auto-generated if None.
            skip_lesion_analysis: If True, skip experimental lesion analysis.

        Returns:
            ScreeningResult with all screening data.
        """
        if screening_id is None:
            screening_id = uuid.uuid4().hex[:16]

        image_id = os.path.splitext(os.path.basename(image_path))[0]
        timestamp = datetime.now().isoformat()

        result = ScreeningResult(
            screening_id=screening_id,
            image_id=image_id,
            timestamp=timestamp,
            image_path=image_path,
        )

        try:
            # ─── Step 1: Image Quality Assessment ───
            quality_result = self.quality_assessor.assess(image_path)
            result.quality = quality_result.to_dict()

            # Reject unusable images
            if quality_result.status == "UNUSABLE":
                result.status = "REJECTED"
                result.error_message = quality_result.message
                self._save_result(result)
                return result

            # ─── Step 2: DR Classification ───
            prediction_result = self.classifier.predict(image_path)
            result.prediction = prediction_result.to_dict()

            # ─── Step 3: Grad-CAM Explainability ───
            gradcam_result = self.gradcam_generator.generate(
                image_path,
                output_dir=self.results_dir,
                session_id=screening_id,
                target_class=prediction_result.level,
            )
            result.explainability = gradcam_result.to_dict()

            # ─── Step 4: Experimental Lesion Analysis ───
            if not skip_lesion_analysis:
                lesion_result = self.retinal_analyzer.analyze(
                    image_path,
                    output_dir=self.results_dir,
                    session_id=screening_id,
                )
                result.lesion_evidence = lesion_result.to_dict()

            result.status = "COMPLETED"

        except FileNotFoundError as e:
            result.status = "ERROR"
            result.error_message = str(e)
        except Exception as e:
            result.status = "ERROR"
            result.error_message = f"Screening pipeline error: {type(e).__name__}"

        self._save_result(result)
        return result

    def _save_result(self, result: ScreeningResult):
        """Save screening result as JSON."""
        os.makedirs(self.results_dir, exist_ok=True)
        result_path = os.path.join(
            self.results_dir,
            f"{result.screening_id}_result.json"
        )
        with open(result_path, "w", encoding="utf-8") as f:
            f.write(result.to_json())


# ──────────────────────────────────────────────────────────────
# Singleton pipeline instance
# ──────────────────────────────────────────────────────────────

_pipeline_instance = None


def get_pipeline(model_path: str = "models/netraintellix_resnet18.pth",
                 results_dir: str = "results") -> ScreeningPipeline:
    """Get or create the global pipeline instance."""
    global _pipeline_instance
    if _pipeline_instance is None:
        _pipeline_instance = ScreeningPipeline(model_path, results_dir)
    return _pipeline_instance
