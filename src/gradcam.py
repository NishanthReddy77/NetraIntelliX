import os
import sys

import cv2
import numpy as np
import torch
import torch.nn as nn
from torchvision import models
from pytorch_grad_cam import GradCAM
from pytorch_grad_cam.utils.model_targets import ClassifierOutputTarget
from pytorch_grad_cam.utils.image import show_cam_on_image

from preprocessing.image_preprocessing import preprocess_image


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

model = models.resnet18(weights=None)

model.fc = nn.Linear(
    model.fc.in_features,
    5
)

model.load_state_dict(
    torch.load(
        "models/netraintellix_resnet18.pth",
        map_location=device
    )
)

model = model.to(device)
model.eval()


def generate_gradcam(image_path):

    image = preprocess_image(image_path)

    image_rgb = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    rgb_float = image_rgb.astype(np.float32) / 255.0

    tensor = torch.tensor(
        rgb_float,
        dtype=torch.float32
    ).permute(2, 0, 1)

    mean = torch.tensor(
        [0.485, 0.456, 0.406]
    ).view(3, 1, 1)

    std = torch.tensor(
        [0.229, 0.224, 0.225]
    ).view(3, 1, 1)

    tensor = (tensor - mean) / std
    tensor = tensor.unsqueeze(0).to(device)

    with torch.no_grad():
        output = model(tensor)
        prediction = output.argmax(dim=1).item()

    target_layers = [model.layer4[-1]]

    cam = GradCAM(
        model=model,
        target_layers=target_layers
    )

    targets = [
        ClassifierOutputTarget(prediction)
    ]

    grayscale_cam = cam(
        input_tensor=tensor,
        targets=targets
    )[0]

    visualization = show_cam_on_image(
        rgb_float,
        grayscale_cam,
        use_rgb=True
    )

    os.makedirs("results", exist_ok=True)

    output_path = "results/gradcam_result.jpg"

    original = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    combined = np.hstack([
        original,
        visualization
    ])

    cv2.imwrite(
        output_path,
        cv2.cvtColor(
            combined,
            cv2.COLOR_RGB2BGR
        )
    )

    confidence = torch.softmax(
        output,
        dim=1
    )[0, prediction].item()

    print(f"Predicted DR Level: {prediction}")
    print(f"Confidence: {confidence * 100:.2f}%")
    print(f"Grad-CAM saved to: {output_path}")


if len(sys.argv) != 2:

    print(
        "Usage: python src/gradcam.py <image_path>"
    )

    sys.exit(1)


generate_gradcam(sys.argv[1])