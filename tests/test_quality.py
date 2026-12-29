import unittest
import os
import cv2
import numpy as np

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.quality.quality_assessment import ImageQualityAssessor, QualityResult


class TestQualityAssessment(unittest.TestCase):

    def setUp(self):
        self.assessor = ImageQualityAssessor()
        self.good_image_path = "data/train_images/001639a390f0.png"
        self.blurry_image_path = "results/blurry_test.png"

        # Create a dark test image
        self.dark_image_path = "results/dark_test.png"
        dark_img = np.zeros((224, 224, 3), dtype=np.uint8)
        cv2.imwrite(self.dark_image_path, dark_img)

    def test_gradeable_image(self):
        res = self.assessor.assess(self.good_image_path)
        self.assertIsInstance(res, QualityResult)
        self.assertIn(res.status, ["GRADEABLE", "BORDERLINE"])
        self.assertGreater(res.score, 0)
        self.assertGreater(res.focus_score, 0)

    def test_blurry_image_rejection(self):
        if os.path.exists(self.blurry_image_path):
            res = self.assessor.assess(self.blurry_image_path)
            self.assertEqual(res.status, "UNUSABLE")
            self.assertIn("blurry", res.message.lower())

    def test_dark_image_rejection(self):
        res = self.assessor.assess(self.dark_image_path)
        self.assertEqual(res.status, "UNUSABLE")
        self.assertIn("dark", res.message.lower())


if __name__ == '__main__':
    unittest.main()
