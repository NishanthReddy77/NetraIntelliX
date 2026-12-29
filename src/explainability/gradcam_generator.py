"""
NetraIntelliX — Grad-CAM Explainability Module

Generates Grad-CAM visualizations to highlight image regions that contributed
to the model's prediction. Uses the pytorch-grad-cam library.

IMPORTANT DISCLAIMER:
    Grad-CAM shows regions contributing to the model prediction.
    It does NOT by itself identify or confirm specific retinal lesions.
"""

import os
import uuid
import cv2
import numpy as np
import torch
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from pytorch_grad_cam.utils.image import show_cam_on_image
from dataclasses import dataclass, asdict
from typing import Optional

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from preprocessing.image_preprocessing import preprocess_to_tensor


@dataclass
class GradCAMResult:
    """Structured result from Grad-CAM generation."""
    original_path: str        # Path to saved original image
    heatmap_path: str         # Path to saved heatmap overlay
    combined_path: str        # Path to side-by-side image
    predicted_class: int      # Class the Grad-CAM targeted
    session_id: str           # Unique session identifier

    def to_dict(self):
        return asdict(self)


class GradCAMGenerator:
    """
    Generates Grad-CAM visualizations for DR classification model.

    Usage:
        from src.classification.classifier import DRClassifier
        classifier = DRClassifier("models/netraintellix_resnet18.pth")
        generator = GradCAMGenerator(classifier.get_model(), classifier.get_device())
        result = generator.generate("path/to/image.png", output_dir="results")
    """

    def __init__(self, model, device, target_layer_name: str = "layer4"):
        """
        Initialize the Grad-CAM generator.

        Args:
            model: The trained PyTorch model.
            device: The device the model is on.
            target_layer_name: Name of the target layer for Grad-CAM.
        """
        self.model = model
        self.device = device
        self.target_layers = self._get_target_layers(target_layer_name)

    def _get_target_layers(self, layer_name: str):
        """Get the target layers from the model."""
        layer = getattr(self.model, layer_name, None)
        if layer is None:
            raise ValueError(f"Target layer '{layer_name}' not found in model.")
        # Use the last block in the layer
        return [layer[-1]]

    def generate(self, image_path: str, output_dir: str = "results",
                 session_id: Optional[str] = None,
                 target_class: Optional[int] = None) -> GradCAMResult:
        """
        Generate Grad-CAM visualization for a fundus image.

        Args:
            image_path: Path to the input image.
            output_dir: Directory to save output images.
            session_id: Unique session ID for filenames. Auto-generated if None.
            target_class: Class to generate Grad-CAM for. If None, uses predicted class.

        Returns:
            GradCAMResult with paths to generated images.
        """
        if session_id is None:
            session_id = uuid.uuid4().hex[:12]

        os.makedirs(output_dir, exist_ok=True)

        # Preprocess image
        tensor, rgb_float = preprocess_to_tensor(image_path)
        tensor = tensor.to(self.device)

        # Get prediction if target_class not specified
        if target_class is None:
            with torch.no_grad():
                output = self.model(tensor)
                target_class = output.argmax(dim=1).item()

        # Generate Grad-CAM
        cam = GradCAM(model=self.model, target_layers=self.target_layers)
        targets = [ClassifierOutputTarget(target_class)]
        grayscale_cam = cam(input_tensor=tensor, targets=targets)[0]

        # Create visualizations
        visualization = show_cam_on_image(rgb_float, grayscale_cam, use_rgb=True)

        # Original image (RGB)
        original_rgb = (rgb_float * 255).astype(np.uint8)

        # Side-by-side
        combined = np.hstack([original_rgb, visualization])

        # Save images
        original_path = os.path.join(output_dir, f"{session_id}_original.jpg")
        heatmap_path = os.path.join(output_dir, f"{session_id}_gradcam.jpg")
        combined_path = os.path.join(output_dir, f"{session_id}_combined.jpg")

        cv2.imwrite(original_path, cv2.cvtColor(original_rgb, cv2.COLOR_RGB2BGR))
        cv2.imwrite(heatmap_path, cv2.cvtColor(visualization, cv2.COLOR_RGB2BGR))
        cv2.imwrite(combined_path, cv2.cvtColor(combined, cv2.COLOR_RGB2BGR))

        # Also save to the legacy location for backward compatibility
        legacy_path = os.path.join(output_dir, "gradcam_result.jpg")
        cv2.imwrite(legacy_path, cv2.cvtColor(combined, cv2.COLOR_RGB2BGR))

        return GradCAMResult(
            original_path=original_path,
            heatmap_path=heatmap_path,
            combined_path=combined_path,
            predicted_class=target_class,
            session_id=session_id,
        )
