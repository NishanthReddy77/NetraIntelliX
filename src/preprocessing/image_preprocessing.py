"""
NetraIntelliX — Image Preprocessing Module

Provides all preprocessing steps needed for retinal fundus images.
Pipeline: load → crop black borders → pad to square → resize → CLAHE

IMPORTANT: These preprocessing steps MUST match what was used during training.
Do not modify the core pipeline without retraining the model.
"""

import cv2
import numpy as np
import torch


# ──────────────────────────────────────────────────────────────
# Core preprocessing functions (preserved from training pipeline)
# ──────────────────────────────────────────────────────────────

def load_image(image_path):
    """Load an image from disk using OpenCV (BGR format)."""
    image = cv2.imread(image_path)
    if image is None:
        raise FileNotFoundError(f"Could not load image: {image_path}")
    return image


def crop_black_border(image, threshold=10):
    """
    Remove black borders commonly found in fundus photographs.

    Args:
        image: BGR image (numpy array).
        threshold: Pixel intensity below which is considered black border.

    Returns:
        Cropped image with black borders removed.
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY)
    coords = cv2.findNonZero(thresh)

    if coords is None:
        return image

    x, y, w, h = cv2.boundingRect(coords)
    return image[y:y + h, x:x + w]


def pad_to_square(image):
    """
    Pad image to a square shape with black borders.
    Preserves aspect ratio before resize.
    """
    height, width = image.shape[:2]
    size = max(height, width)

    top = (size - height) // 2
    bottom = size - height - top
    left = (size - width) // 2
    right = size - width - left

    return cv2.copyMakeBorder(
        image, top, bottom, left, right,
        cv2.BORDER_CONSTANT, value=(0, 0, 0)
    )


def resize_image(image, size=(224, 224)):
    """Resize image to target dimensions."""
    return cv2.resize(image, size, interpolation=cv2.INTER_AREA)


def apply_clahe(image, clip_limit=2.0, grid_size=(8, 8)):
    """
    Apply Contrast Limited Adaptive Histogram Equalization (CLAHE).
    Enhances local contrast — particularly useful for retinal images
    where illumination can be uneven.
    """
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)

    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
    enhanced_l = clahe.apply(l_channel)

    enhanced_lab = cv2.merge((enhanced_l, a_channel, b_channel))
    return cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)


# ──────────────────────────────────────────────────────────────
# Composite preprocessing pipeline
# ──────────────────────────────────────────────────────────────

def preprocess_image(image_path, size=(224, 224)):
    """
    Full preprocessing pipeline for a fundus image.
    Returns a BGR numpy array (uint8) of shape (size[1], size[0], 3).

    Pipeline: load → crop black borders → pad to square → resize → CLAHE
    """
    image = load_image(image_path)
    image = crop_black_border(image)
    image = pad_to_square(image)
    image = resize_image(image, size)
    image = apply_clahe(image)
    return image


def preprocess_to_tensor(image_path, size=(224, 224),
                         mean=(0.485, 0.456, 0.406),
                         std=(0.229, 0.224, 0.225)):
    """
    Full preprocessing pipeline returning a normalized PyTorch tensor
    ready for model inference.

    Returns:
        tensor: Shape (1, 3, H, W), float32, normalized with ImageNet stats.
        rgb_float: Shape (H, W, 3), float32 in [0, 1] range (for Grad-CAM visualization).
    """
    image = preprocess_image(image_path, size)

    # Convert BGR → RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    rgb_float = image_rgb.astype(np.float32) / 255.0

    # Build tensor: (H, W, 3) → (3, H, W)
    tensor = torch.tensor(rgb_float, dtype=torch.float32).permute(2, 0, 1)

    # Normalize with ImageNet statistics
    mean_t = torch.tensor(list(mean)).view(3, 1, 1)
    std_t = torch.tensor(list(std)).view(3, 1, 1)
    tensor = (tensor - mean_t) / std_t

    # Add batch dimension: (3, H, W) → (1, 3, H, W)
    tensor = tensor.unsqueeze(0)

    return tensor, rgb_float
