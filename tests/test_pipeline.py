import unittest
import os

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.pipeline.screening_pipeline import ScreeningPipeline, ScreeningResult


class TestScreeningPipeline(unittest.TestCase):

    def setUp(self):
        self.pipeline = ScreeningPipeline("models/netraintellix_resnet18.pth")
        self.sample_img_path = "data/train_images/001639a390f0.png"

    def test_pipeline_execution(self):
        res = self.pipeline.screen(self.sample_img_path, screening_id="test_run_01")
        
        self.assertIsInstance(res, ScreeningResult)
        self.assertEqual(res.screening_id, "test_run_01")
        self.assertEqual(res.status, "COMPLETED")
        self.assertIsNotNone(res.quality)
        self.assertIsNotNone(res.prediction)
        self.assertIsNotNone(res.explainability)
        self.assertTrue(os.path.exists(res.explainability["combined_path"]))


if __name__ == '__main__':
    unittest.main()
