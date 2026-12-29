import os
import sys

import cv2
import torch
import torch.nn as nn
from torchvision import models

from dataset import APTOSDataset
from preprocessing.image_preprocessing import preprocess_image


# --------------------------------------------------
# Setup
# --------------------------------------------------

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


# --------------------------------------------------
# Prediction
# --------------------------------------------------

def predict(image_path):

    image = preprocess_image(image_path)

    image = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2RGB
    )

    image = torch.tensor(
        image,
        dtype=torch.float32
    )

    image = image.permute(2, 0, 1)

    image = image / 255.0

    mean = torch.tensor(
        [0.485, 0.456, 0.406]
    ).view(3, 1, 1)

    std = torch.tensor(
        [0.229, 0.224, 0.225]
    ).view(3, 1, 1)

    image = (image - mean) / std

    image = image.unsqueeze(0)
    image = image.to(device)

    with torch.no_grad():

        outputs = model(image)

        probabilities = torch.softmax(
            outputs,
            dim=1
        )

        confidence, prediction = torch.max(
            probabilities,
            dim=1
        )

    return (
        prediction.item(),
        confidence.item()
    )


# --------------------------------------------------
# Command-line usage
# --------------------------------------------------

if len(sys.argv) != 2:

    print(
        "Usage: python src/predict.py <image_path>"
    )

    sys.exit(1)


image_path = sys.argv[1]

if not os.path.exists(image_path):

    print(
        f"Image not found: {image_path}"
    )

    sys.exit(1)


level, confidence = predict(image_path)

severity_names = {
    0: "No Diabetic Retinopathy",
    1: "Mild Diabetic Retinopathy",
    2: "Moderate Diabetic Retinopathy",
    3: "Severe Diabetic Retinopathy",
    4: "Proliferative Diabetic Retinopathy"
}

severity = severity_names[level]

referable = "YES" if level >= 2 else "NO"

print(f"Predicted DR Level: {level}")
print(f"Severity: {severity}")
print(f"Confidence: {confidence * 100:.2f}%")
print(f"Referable DR: {referable}")