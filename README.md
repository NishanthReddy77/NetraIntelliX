# NetraIntelliX — Explainable AI-Powered Diabetic Retinopathy Screening Platform

**SIH 2026 Prototype**

NetraIntelliX is an explainable AI-assisted diabetic retinopathy (DR) screening platform designed for primary healthcare centers, vision centers, and rural telemedicine workflows.

> **CRITICAL CLINICAL DISCLAIMER:** NetraIntelliX is a research and prototype system. It is **NOT** an autonomous clinical diagnosis tool. All AI recommendations require mandatory review by a certified ophthalmologist.

---

## 1. Project Overview

Diabetic Retinopathy is a leading cause of preventable blindness. Early detection via fundus screening in rural/primary healthcare is constrained by specialist scarcity and ungradable image captures. 

NetraIntelliX provides an end-to-end explainable screening workflow that:
- Filters out poor-quality (blurry, dark, overexposed) fundus images with actionable recapture guidance.
- Grades DR severity into 5 ICDR levels (0: No DR to 4: Proliferative DR).
- Identifies **Referable DR** (Level 2+) requiring urgent specialist referral.
- Highlights predictive regions using **Grad-CAM visual heatmaps**.
- Supports **human-in-the-loop specialist review** (Approve / Override).
- Simulates district-level telemedicine screening capacity and bottlenecks using **MATLAB / Simulink**.

---

## 2. Key Features

- **Automated Image Quality Gatekeeper**:
  - Focus estimation via Laplacian variance.
  - Illumination checks (mean grayscale intensity).
  - Field-of-view (FOV) retinal coverage calculation.
  - Quality categories: `GRADEABLE`, `BORDERLINE`, `UNUSABLE`.
- **DR Severity Classifier**:
  - ResNet-18 trained on APTOS 2019 dataset.
  - 5 output classes (Levels 0–4) with confidence probabilities.
  - Referable DR flag (Level 2+ = Positive).
- **Explainable AI (Grad-CAM)**:
  - Generates side-by-side original + heatmap images targeting `layer4[-1]`.
- **Specialist Review & Audit Log**:
  - Human-in-the-loop review interface allowing specialist approval or severity override with clinical notes.
  - Persistent JSON screening history and search filters.
- **Self-Contained Reporting**:
  - Standalone HTML reports with base64-embedded visual evidence.
- **District Screening Capacity Simulation**:
  - MATLAB / Simulink discrete-event model for evaluating district throughput, bandwidth, and specialist review bottlenecks.

---

## 3. Architecture

```
Fundus Image Upload
        │
        ▼
Image Quality Gatekeeper (Focus, Brightness, FOV)
        │
  ┌─────┴────────────────────────┐
  ▼                              ▼
UNUSABLE                     GRADEABLE / BORDERLINE
  │                              │
Recapture Guidance Message      Preprocessing Pipeline (Crop → Pad → Resize → CLAHE)
                                 │
                                 ▼
                                ResNet-18 DR Severity Grading (Levels 0–4)
                                 │
                                 ├────────────────────────┐
                                 ▼                        ▼
                                Referable DR (Level 2+)  Grad-CAM Heatmap Generation
                                 │                        │
                                 └───────────┬────────────┘
                                             ▼
                                 Experimental Lesion Analysis
                                             │
                                             ▼
                                 Standalone HTML Report Generation
                                             │
                                             ▼
                                 Specialist Human-in-the-Loop Review
```

---

## 4. AI Pipeline Specifications

- **Input Size**: 224 × 224 pixels (RGB)
- **Model Architecture**: ResNet-18
- **Normalization**: ImageNet mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`
- **Contrast Enhancement**: CLAHE (clip limit: 2.0, tile grid: 8×8)
- **Grad-CAM Target Layer**: `model.layer4[-1]`
- **Active Model Checkpoint**: `models/netraintellix_resnet18.pth`

---

## 5. Model Performance (Validation Set)

Evaluated on 733 validation samples from APTOS 2019 dataset:
- **Referable DR Sensitivity**: **97.54%**
- **Referable DR Specificity**: **81.47%**
- **Referable DR ROC-AUC**: **0.9560**
- **Referable DR PR-AUC**: **0.9108**
- **Overall 5-Class Accuracy**: **76.53%**

*(Results saved under `results/metrics.json` and `results/evaluation_report.txt`)*

---

## 6. Project Structure

```
NetraIntelliX/
├── app/
│   ├── backend/
│   │   └── main.py              # FastAPI Backend REST server & static router
│   └── frontend/
│       ├── dist/                # Production bundled React SPA
│       ├── src/                 # React components & pages
│       ├── index.html
│       ├── package.json
│       └── vite.config.js
├── src/
│   ├── preprocessing/           # Image loading, crop, pad, resize, CLAHE
│   ├── quality/                 # Image Quality Gatekeeper
│   ├── classification/          # ResNet-18 DR Classifier
│   ├── explainability/          # Grad-CAM Heatmap Generator
│   ├── lesions/                 # Experimental retinal structure analysis
│   ├── evaluation/              # Model evaluation script
│   ├── reporting/               # HTML Report Generator & Jinja2 templates
│   └── pipeline/                # Unified Screening Pipeline (no subprocess)
├── models/
│   └── netraintellix_resnet18.pth # Trained PyTorch ResNet-18 checkpoint
├── data/
│   ├── train.csv                # APTOS 2019 dataset labels
│   └── train_images/            # Training fundus images
├── results/                     # Screening history, metrics, confusion matrix
├── reports/                     # Generated HTML screening reports
├── simulink/                    # MATLAB / Simulink throughput simulation
├── tests/                       # Automated unit & integration tests
├── configs/
│   └── data_config.yaml         # Central configurable thresholds
├── streamlit_app.py             # Fallback Streamlit Interface
├── requirements.txt
├── README.md
└── .gitignore
```

---

## 7. Installation & Setup (Windows)

### Prerequisites
- Python 3.11
- CUDA-enabled NVIDIA GPU (GTX 1650 or higher recommended)
- Node.js v18+ (for frontend development)

### Environment Setup
```powershell
# Activate Python Virtual Environment
.\venv\Scripts\Activate.ps1

# Install Dependencies
pip install -r requirements.txt
```

---

## 8. Running the Application

### Option A: Complete System (FastAPI + React Frontend)
Launch the FastAPI backend server. It serves both REST APIs and the React web application on port 8000:
```powershell
.\venv\Scripts\python.exe -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000
```
Open your browser and navigate to: **`http://localhost:8000`**

### Option B: React Frontend Development Mode (Vite)
If you want hot-reloading frontend development:
```cmd
# Terminal 1: Run Backend
.\venv\Scripts\python.exe -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2: Run Frontend Dev Server
cd app\frontend
npm run dev
```
Open your browser and navigate to: **`http://localhost:5173`**

### Option C: Fallback Streamlit Interface
```powershell
.\venv\Scripts\streamlit.exe run streamlit_app.py
```
Open your browser and navigate to: **`http://localhost:8501`**

---

## 9. Running Tests & Evaluation

### Run Automated Test Suite
```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
```

### Run Standalone Model Evaluation
```powershell
.\venv\Scripts\python.exe -m src.evaluation.evaluate
```

---

## 10. MATLAB / Simulink Simulation

To run the district-level screening throughput simulation in MATLAB:
```matlab
% In MATLAB command window:
cd simulink
plot_simulation
```
This generates `simulation_results.png` displaying throughput, queue backlog, and specialist utilization. See `simulink/simulink_model_spec.md` for the complete block diagram specification.

---

## 11. Human-in-the-Loop Protocol

NetraIntelliX enforces human-in-the-loop review:
1. Every screening output defaults to **`PENDING`** specialist review.
2. A certified ophthalmologist enters their Reviewer ID.
3. The specialist can **Approve** or **Override** the DR severity level.
4. Clinical notes and sign-off timestamps are saved to the persistent audit log.
5. Generated reports explicitly display the specialist review status.
