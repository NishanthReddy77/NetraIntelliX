"""
NetraIntelliX — Standalone Model Evaluation Module

Evaluates the saved PyTorch model checkpoint against the dataset split
without retraining or modifying the checkpoint.

Calculates:
- Overall Accuracy
- Macro F1, Precision, Recall
- Per-class metrics (0-4)
- Confusion Matrix (saved as image + text)
- Referable DR Metrics (Sensitivity, Specificity, ROC-AUC, PR-AUC)

Saves all outputs to `results/`.
"""

import os
import json
import torch
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support,
    confusion_matrix, roc_auc_score, precision_recall_curve, auc
)
from torch.utils.data import DataLoader, random_split

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from dataset import APTOSDataset
from classification.classifier import DRClassifier, SEVERITY_NAMES


def evaluate_model(
    model_path: str = "models/netraintellix_resnet18.pth",
    csv_file: str = "data/train.csv",
    image_dir: str = "data/train_images",
    results_dir: str = "results",
    batch_size: int = 16,
    num_samples: int = None
):
    """
    Evaluate the saved model and export evaluation artifacts.
    """
    os.makedirs(results_dir, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[Evaluation] Using device: {device}")

    # Load dataset
    dataset = APTOSDataset(csv_file, image_dir)
    total_len = len(dataset)
    
    train_size = int(0.8 * total_len)
    val_size = total_len - train_size
    
    _, val_dataset = random_split(
        dataset,
        [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )

    if num_samples and num_samples < len(val_dataset):
        indices = list(range(num_samples))
        val_dataset = torch.utils.data.Subset(val_dataset, indices)
        print(f"[Evaluation] Running on subset of {num_samples} validation samples.")
    else:
        print(f"[Evaluation] Running on full validation set of {len(val_dataset)} samples.")

    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=0
    )

    # Instantiate classifier
    classifier = DRClassifier(model_path, device=str(device))
    model = classifier.get_model()

    y_true = []
    y_pred = []
    y_probs = []

    print("[Evaluation] Running model inference...")
    with torch.no_grad():
        for images, labels in val_loader:
            images = images.to(device)
            outputs = model(images)
            probs = torch.softmax(outputs, dim=1)
            preds = torch.argmax(probs, dim=1)

            y_true.extend(labels.cpu().numpy())
            y_pred.extend(preds.cpu().numpy())
            y_probs.extend(probs.cpu().numpy())

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    y_probs = np.array(y_probs)

    # 1. Overall & Per-class metrics
    acc = accuracy_score(y_true, y_pred)
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, average=None, labels=[0, 1, 2, 3, 4], zero_division=0
    )
    macro_precision, macro_recall, macro_f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )

    per_class_metrics = {}
    for c in range(5):
        per_class_metrics[f"class_{c}_{SEVERITY_NAMES[c]}"] = {
            "precision": float(round(precision[c], 4)),
            "recall": float(round(recall[c], 4)),
            "f1_score": float(round(f1[c], 4)),
            "support": int(support[c])
        }

    # 2. Confusion Matrix
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1, 2, 3, 4])

    # 3. Referable DR Metrics (Level 2,3,4 = Positive; 0,1 = Negative)
    ref_true = (y_true >= 2).astype(int)
    ref_pred = (y_pred >= 2).astype(int)
    ref_prob = y_probs[:, 2:].sum(axis=1)  # Sum of probabilities for Level 2, 3, 4

    tp = int(np.sum((ref_true == 1) & (ref_pred == 1)))
    tn = int(np.sum((ref_true == 0) & (ref_pred == 0)))
    fp = int(np.sum((ref_true == 0) & (ref_pred == 1)))
    fn = int(np.sum((ref_true == 1) & (ref_pred == 0)))

    sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    ref_acc = (tp + tn) / len(ref_true)

    try:
        roc_auc = float(roc_auc_score(ref_true, ref_prob))
    except Exception:
        roc_auc = 0.0

    try:
        p_curve, r_curve, _ = precision_recall_curve(ref_true, ref_prob)
        pr_auc = float(auc(r_curve, p_curve))
    except Exception:
        pr_auc = 0.0

    # Compile structured metrics
    metrics_summary = {
        "dataset_samples_evaluated": len(y_true),
        "overall_accuracy": float(round(acc, 4)),
        "macro_metrics": {
            "precision": float(round(macro_precision, 4)),
            "recall": float(round(macro_recall, 4)),
            "f1_score": float(round(macro_f1, 4))
        },
        "referable_dr_metrics": {
            "sensitivity": float(round(sensitivity, 4)),
            "specificity": float(round(specificity, 4)),
            "accuracy": float(round(ref_acc, 4)),
            "roc_auc": float(round(roc_auc, 4)),
            "pr_auc": float(round(pr_auc, 4)),
            "confusion_matrix": {
                "TP": tp, "TN": tn, "FP": fp, "FN": fn
            }
        },
        "per_class_metrics": per_class_metrics,
        "confusion_matrix": cm.tolist()
    }

    # Save JSON metrics
    metrics_json_path = os.path.join(results_dir, "metrics.json")
    with open(metrics_json_path, "w", encoding="utf-8") as f:
        json.dump(metrics_summary, f, indent=2)

    # Plot Confusion Matrix
    plt.figure(figsize=(8, 6))
    plt.imshow(cm, interpolation="nearest", cmap=plt.cm.Blues)
    plt.title("NetraIntelliX - DR Classification Confusion Matrix")
    plt.colorbar()
    tick_marks = np.arange(5)
    labels = ["0: None", "1: Mild", "2: Mod", "3: Sev", "4: Prolif"]
    plt.xticks(tick_marks, labels, rotation=45)
    plt.yticks(tick_marks, labels)

    thresh = cm.max() / 2.
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            plt.text(j, i, format(cm[i, j], 'd'),
                     horizontalalignment="center",
                     color="white" if cm[i, j] > thresh else "black")

    plt.tight_layout()
    plt.ylabel("True Label")
    plt.xlabel("Predicted Label")
    cm_img_path = os.path.join(results_dir, "confusion_matrix.png")
    plt.savefig(cm_img_path, dpi=300)
    plt.close()

    # Save formatted summary report
    report_text = f"""
======================================================================
NETRAINTELLIX MODEL EVALUATION REPORT
======================================================================
Evaluated Model: {model_path}
Evaluation Samples: {len(y_true)}
Device: {device}

1. OVERALL CLASSIFICATION PERFORMANCE
----------------------------------------------------------------------
Accuracy:         {acc * 100:.2f}%
Macro Precision:  {macro_precision * 100:.2f}%
Macro Recall:     {macro_recall * 100:.2f}%
Macro F1 Score:   {macro_f1 * 100:.2f}%

2. REFERABLE DR SCREENING PERFORMANCE (Level 2+)
----------------------------------------------------------------------
Referable DR Sensitivity: {sensitivity * 100:.2f}%
Referable DR Specificity: {specificity * 100:.2f}%
Referable DR Accuracy:    {ref_acc * 100:.2f}%
ROC-AUC Score:            {roc_auc:.4f}
PR-AUC Score:             {pr_auc:.4f}

Confusion Matrix (Referable DR):
  True Positives (TP):  {tp}
  True Negatives (TN):  {tn}
  False Positives (FP): {fp}
  False Negatives (FN): {fn}

3. PER-CLASS METRICS
----------------------------------------------------------------------
"""
    for c in range(5):
        report_text += f"Level {c} ({SEVERITY_NAMES[c]}):\n"
        report_text += f"  Precision: {precision[c]*100:.2f}%\n"
        report_text += f"  Recall:    {recall[c]*100:.2f}%\n"
        report_text += f"  F1-Score:  {f1[c]*100:.2f}%\n"
        report_text += f"  Support:   {support[c]}\n\n"

    report_txt_path = os.path.join(results_dir, "evaluation_report.txt")
    with open(report_txt_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"[Evaluation] Completed. Results saved to {results_dir}:")
    print(f"  - {metrics_json_path}")
    print(f"  - {cm_img_path}")
    print(f"  - {report_txt_path}")

    return metrics_summary


if __name__ == "__main__":
    evaluate_model()
