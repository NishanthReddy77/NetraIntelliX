import unittest
import os
import numpy as np
import torch
import cv2

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.preprocessing.image_preprocessing import (
    load_image, crop_black_border, pad_to_square, resize_image, apply_clahe,
    preprocess_image, preprocess_to_tensor
)


class TestImagePreprocessing(unittest.TestCase):

    def setUp(self):
        self.sample_img_path = "data/train_images/001639a390f0.png"

    def test_load_image(self):
        img = load_image(self.sample_img_path)
        self.assertIsNotNone(img)
        self.assertIsInstance(img, np.ndarray)
        self.assertEqual(len(img.shape), 3)

    def test_crop_pad_resize(self):
        img = load_image(self.sample_img_path)
        cropped = crop_black_border(img)
        self.assertLessEqual(cropped.shape[0], img.shape[0])
        
        padded = pad_to_square(cropped)
        self.assertEqual(padded.shape[0], padded.shape[1])
        
        resized = resize_image(padded, (224, 224))
        self.assertEqual(resized.shape, (224, 224, 3))

    def test_preprocess_to_tensor(self):
        tensor, rgb_float = preprocess_to_tensor(self.sample_img_path)
        self.assertIsInstance(tensor, torch.Tensor)
        self.assertEqual(tensor.shape, (1, 3, 224, 224))
        self.assertEqual(rgb_float.shape, (224, 224, 3))
        self.assertGreaterEqual(rgb_float.min(), 0.0)
        self.assertLessEqual(rgb_float.max(), 1.0)


if __name__ == '__main__':
    unittest.main()
