import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from sklearn.metrics import confusion_matrix
from torchvision import models


from dataset import APTOSDataset


dataset = APTOSDataset(
    "data/train.csv",
    "data/train_images"
)

train_size = int(0.8 * len(dataset))
val_size = len(dataset) - train_size

train_dataset, val_dataset = random_split(
    dataset,
    [train_size, val_size],
    generator=torch.Generator().manual_seed(42)
)

print("Total:", len(dataset))
print("Training:", len(train_dataset))
print("Validation:", len(val_dataset))

train_loader = DataLoader(
    train_dataset,
    batch_size=8,
    shuffle=True,
    num_workers=0
)

val_loader = DataLoader(
    val_dataset,
    batch_size=8,
    shuffle=False,
    num_workers=0
)

print("Training batches:", len(train_loader))
print("Validation batches:", len(val_loader))

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

print("Device:", device)

model = models.resnet18(weights="DEFAULT")

model.fc = nn.Linear(
    model.fc.in_features,
    5
)

model = model.to(device)

print("Model ready")


class_counts = torch.tensor(
    [1805, 370, 999, 193, 295],
    dtype=torch.float32
)

class_weights = 1.0 / class_counts
class_weights = class_weights / class_weights.sum() * 5

class_weights = class_weights.to(device)

criterion = nn.CrossEntropyLoss(
    weight=class_weights
)

optimizer = torch.optim.Adam(
    model.parameters(),
    lr=0.00005
)
print("Loss and optimizer ready")
num_epochs = 5

for epoch in range(num_epochs):

    model.train()

    running_loss = 0.0

    for images, labels in train_loader:

        images = images.to(device)
        labels = labels.to(device)

        optimizer.zero_grad()

        outputs = model(images)

        loss = criterion(outputs, labels)

        loss.backward()

        optimizer.step()

        running_loss += loss.item()

    average_loss = running_loss / len(train_loader)

    print(
        f"Epoch [{epoch + 1}/{num_epochs}], "
        f"Training Loss: {average_loss:.4f}"
    )

    
model.eval()

correct = 0
total = 0

all_labels = []
all_predictions = []

with torch.no_grad():

    for images, labels in val_loader:

        images = images.to(device)
        labels = labels.to(device)

        outputs = model(images)

        _, predicted = torch.max(outputs, 1)

        total += labels.size(0)
        correct += (predicted == labels).sum().item()

accuracy = 100 * correct / total

print(f"Validation Accuracy: {accuracy:.2f}%")

correct = 0
total = 0

with torch.no_grad():

    for images, labels in val_loader:

        images = images.to(device)
        labels = labels.to(device)

        outputs = model(images)

        _, predicted = torch.max(outputs, 1)
        all_labels.extend(labels.cpu().numpy())
        all_predictions.extend(predicted.cpu().numpy())

        total += labels.size(0)
        correct += (predicted == labels).sum().item()

accuracy = 100 * correct / total

print(f"Validation Accuracy: {accuracy:.2f}%")
cm = confusion_matrix(
    all_labels,
    all_predictions
)

print("Confusion Matrix:")
print(cm)

referable_labels = [label >= 2 for label in all_labels]
referable_predictions = [pred >= 2 for pred in all_predictions]

tp = sum(
    actual and predicted
    for actual, predicted in zip(referable_labels, referable_predictions)
)

tn = sum(
    not actual and not predicted
    for actual, predicted in zip(referable_labels, referable_predictions)
)

fp = sum(
    not actual and predicted
    for actual, predicted in zip(referable_labels, referable_predictions)
)

fn = sum(
    actual and not predicted
    for actual, predicted in zip(referable_labels, referable_predictions)
)

sensitivity = tp / (tp + fn) if (tp + fn) else 0
specificity = tn / (tn + fp) if (tn + fp) else 0

print(f"Referable DR Sensitivity: {sensitivity * 100:.2f}%")
print(f"Referable DR Specificity: {specificity * 100:.2f}%")
import os

os.makedirs("models", exist_ok=True)

torch.save(
    model.state_dict(),
    "models/netraintellix_resnet18.pth"
)

print("Model saved successfully")