import unittest
import os
import torch

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.classification.classifier import DRClassifier, PredictionResult, SEVERITY_NAMES


class TestDRClassifier(unittest.TestCase):

    def setUp(self):
        self.model_path = "models/netraintellix_resnet18.pth"
        self.sample_img_path = "data/train_images/001639a390f0.png"

    def test_classifier_initialization(self):
        classifier = DRClassifier(self.model_path)
        self.assertIsNotNone(classifier.get_model())
        self.assertIsInstance(classifier.get_device(), torch.device)

    def test_prediction_output(self):
        classifier = DRClassifier(self.model_path)
        res = classifier.predict(self.sample_img_path)
        
        self.assertIsInstance(res, PredictionResult)
        self.assertIn(res.level, range(5))
        self.assertEqual(res.severity, SEVERITY_NAMES[res.level])
        self.assertGreaterEqual(res.confidence, 0.0)
        self.assertLessEqual(res.confidence, 1.0)
        self.assertEqual(len(res.probabilities), 5)
        self.assertEqual(res.referable, res.level >= 2)
        self.assertIn(res.referable_label, ["YES", "NO"])


if __name__ == '__main__':
    unittest.main()
