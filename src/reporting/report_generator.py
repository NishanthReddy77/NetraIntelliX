"""
NetraIntelliX — Report Generator Module

Generates professional HTML screening reports from ScreeningResult objects.
Encodes images as base64 so HTML reports are fully self-contained.
"""

import os
import base64
from typing import Optional
from jinja2 import Template

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pipeline.screening_pipeline import ScreeningResult


def image_to_base64(image_path: str) -> Optional[str]:
    """Convert an image file to base64 string for standalone HTML embedding."""
    if not image_path or not os.path.exists(image_path):
        return None
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode("utf-8")
    except Exception:
        return None


class ReportGenerator:
    """Generates standalone HTML and printable reports for screening results."""

    def __init__(self, template_path: Optional[str] = None):
        if template_path is None:
            template_path = os.path.join(
                os.path.dirname(__file__),
                "templates",
                "report_template.html"
            )

        with open(template_path, "r", encoding="utf-8") as f:
            self.template = Template(f.read())

    def generate_html_report(self, result: ScreeningResult, output_dir: str = "reports") -> str:
        """
        Generate a self-contained HTML screening report.

        Args:
            result: ScreeningResult object.
            output_dir: Directory to save report file.

        Returns:
            str: Path to the generated HTML report file.
        """
        os.makedirs(output_dir, exist_ok=True)
        result_dict = result.to_dict()

        # Convert images to base64 for self-contained HTML
        gradcam_b64 = None
        if result.explainability and "combined_path" in result.explainability:
            gradcam_b64 = image_to_base64(result.explainability["combined_path"])

        # Convert experimental lesion images to base64
        if result.lesion_evidence and "evidence" in result.lesion_evidence:
            for item in result.lesion_evidence["evidence"]:
                if "image_path" in item and item["image_path"]:
                    item["b64"] = image_to_base64(item["image_path"])

        rendered_html = self.template.render(
            **result_dict,
            gradcam_b64=gradcam_b64
        )

        report_filename = f"{result.screening_id}_report.html"
        report_path = os.path.join(output_dir, report_filename)

        with open(report_path, "w", encoding="utf-8") as f:
            f.write(rendered_html)

        return report_path
