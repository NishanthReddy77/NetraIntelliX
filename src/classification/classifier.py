"""
NetraIntelliX — DR Classification Module

Clean classifier class for diabetic retinopathy severity prediction.
Loads the trained ResNet-18 model and provides structured prediction results.

DR Levels:
    0 — No Diabetic Retinopathy
    1 — Mild Diabetic Retinopathy
    2 — Moderate Diabetic Retinopathy
    3 — Severe Diabetic Retinopathy
    4 — Proliferative Diabetic Retinopathy

Referable DR: Level 2, 3, or 4.
"""

import os
import torch
import torch.nn as nn
from torchvision import models
from dataclasses import dataclass, asdict, field
from typing import List, Optional

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from preprocessing.image_preprocessing import preprocess_to_tensor


SEVERITY_NAMES = {
    0: "No Diabetic Retinopathy",
    1: "Mild Diabetic Retinopathy",
    2: "Moderate Diabetic Retinopathy",
    3: "Severe Diabetic Retinopathy",
    4: "Proliferative Diabetic Retinopathy",
}

REFERABLE_THRESHOLD = 2  # Level 2+ is referable


@dataclass
class PredictionResult:
    """Structured result from DR classification."""
    level: int                    # 0–4
    severity: str                 # Human-readable severity name
    confidence: float             # Confidence of predicted class (0-1)
    confidence_pct: str           # Formatted percentage string
    probabilities: List[float]    # Probabilities for all 5 classes
    referable: bool               # True if level >= 2
    referable_label: str          # "YES" or "NO"

    def to_dict(self):
        return asdict(self)


class DRClassifier:
    """
    Diabetic Retinopathy classifier using a trained ResNet-18 model.

    Usage:
        classifier = DRClassifier("models/netraintellix_resnet18.pth")
        result = classifier.predict("path/to/fundus.png")
        print(result.level, result.severity, result.confidence_pct)
    """

    def __init__(self, model_path: str, device: Optional[str] = None):
        """
        Initialize the classifier.

        Args:
            model_path: Path to the trained model checkpoint (.pth).
            device: "cuda", "cpu", or None (auto-detect).
        """
        if device is None:
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device)

        self.model_path = model_path
        self.model = self._load_model()

    def _load_model(self) -> nn.Module:
        """Load the trained ResNet-18 model."""
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(
                f"Model checkpoint not found: {self.model_path}. "
                f"Please ensure the trained model file exists."
            )

        model = models.resnet18(weights=None)
        model.fc = nn.Linear(model.fc.in_features, 5)

        state_dict = torch.load(self.model_path, map_location=self.device, weights_only=True)
        model.load_state_dict(state_dict)

        model = model.to(self.device)
        model.eval()
        return model

    def predict(self, image_path: str) -> PredictionResult:
        """
        Run DR classification on a fundus image.

        Args:
            image_path: Path to the preprocessed or raw fundus image.

        Returns:
            PredictionResult with level, severity, confidence, etc.
        """
        tensor, _ = preprocess_to_tensor(image_path)
        tensor = tensor.to(self.device)

        with torch.no_grad():
            outputs = self.model(tensor)
            probabilities = torch.softmax(outputs, dim=1)[0]
            confidence, prediction = torch.max(probabilities, dim=0)

        level = prediction.item()
        probs_list = [round(p, 6) for p in probabilities.cpu().tolist()]

        return PredictionResult(
            level=level,
            severity=SEVERITY_NAMES.get(level, "Unknown"),
            confidence=round(confidence.item(), 6),
            confidence_pct=f"{confidence.item() * 100:.2f}%",
            probabilities=probs_list,
            referable=level >= REFERABLE_THRESHOLD,
            referable_label="YES" if level >= REFERABLE_THRESHOLD else "NO",
        )

    def get_model(self) -> nn.Module:
        """Return the underlying PyTorch model (for Grad-CAM etc.)."""
        return self.model

    def get_device(self) -> torch.device:
        """Return the device the model is running on."""
        return self.device
