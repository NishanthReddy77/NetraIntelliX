"""
NetraIntelliX — FastAPI Backend Application

Exposes RESTful endpoints for screening, report generation, human-in-the-loop review,
metrics, and system health checks. Also mounts the React frontend bundle.
"""

import os
import shutil
import uuid
import json
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, File, UploadFile, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../..")))

from src.pipeline.screening_pipeline import get_pipeline, ScreeningResult
from src.reporting.report_generator import ReportGenerator
from src.evaluation.evaluate import evaluate_model

# ──────────────────────────────────────────────────────────────
# Setup FastAPI app
# ──────────────────────────────────────────────────────────────

app = FastAPI(
    title="NetraIntelliX API",
    description="Explainable AI-Powered Diabetic Retinopathy Screening Platform API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
MODEL_PATH = os.path.join(BASE_DIR, "models", "netraintellix_resnet18.pth")
HISTORY_FILE = os.path.join(RESULTS_DIR, "screening_history.json")
FRONTEND_DIST = os.path.join(BASE_DIR, "app", "frontend", "dist")

os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

# Mount static directories for image serving
app.mount("/static/results", StaticFiles(directory=RESULTS_DIR), name="results_static")

# Pipeline & Report Generator instances
pipeline = get_pipeline(model_path=MODEL_PATH, results_dir=RESULTS_DIR)
report_generator = ReportGenerator()


# ──────────────────────────────────────────────────────────────
# History Management Helpers
# ──────────────────────────────────────────────────────────────

def load_history() -> List[dict]:
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_history(history: List[dict]):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, default=str)


def add_to_history(result: ScreeningResult):
    history = load_history()
    # Remove duplicates if screening_id exists
    history = [h for h in history if h.get("screening_id") != result.screening_id]
    history.insert(0, result.to_dict())
    save_history(history)


# ──────────────────────────────────────────────────────────────
# Pydantic Request/Response Models
# ──────────────────────────────────────────────────────────────

class ReviewRequest(BaseModel):
    reviewer_id: str = Field(..., description="ID or name of the reviewing specialist")
    status: str = Field(..., description="APPROVED or OVERRIDDEN")
    override_level: Optional[int] = Field(None, ge=0, le=4, description="Overridden DR Level 0-4 if status is OVERRIDDEN")
    comments: Optional[str] = Field(None, description="Clinical commentary / review notes")


# ──────────────────────────────────────────────────────────────
# Endpoints
# ──────────────────────────────────────────────────────────────

@app.get("/api/health")
def health_check():
    import torch
    model_exists = os.path.exists(MODEL_PATH)
    gpu_available = torch.cuda.is_available()
    device_name = torch.cuda.get_device_name(0) if gpu_available else "CPU"

    return {
        "status": "HEALTHY",
        "system": "NetraIntelliX AI Screening Engine",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": model_exists,
        "gpu_available": gpu_available,
        "device_name": device_name,
        "version": "1.0.0"
    }


@app.post("/api/screen")
async def screen_image(file: UploadFile = File(...)):
    """
    Upload a retinal fundus image and execute the full screening pipeline:
    Quality check -> Preprocessing -> DR Classification -> Grad-CAM -> Report data
    """
    # 1. Validate file extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".png", ".jpg", ".jpeg"]:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format. Please upload a PNG, JPG, or JPEG retinal image."
        )

    # 2. Save file safely
    screening_id = uuid.uuid4().hex[:12]
    saved_filename = f"{screening_id}{ext}"
    saved_path = os.path.join(UPLOADS_DIR, saved_filename)

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 3. Check file size (limit 10MB)
    if os.path.getsize(saved_path) > 10 * 1024 * 1024:
        os.remove(saved_path)
        raise HTTPException(status_code=400, detail="File size exceeds maximum allowed limit of 10MB.")

    # 4. Run screening pipeline
    result = pipeline.screen(saved_path, screening_id=screening_id)

    # 5. Persist to history
    add_to_history(result)

    return JSONResponse(content=result.to_dict())


@app.get("/api/result/{screening_id}")
def get_result(screening_id: str):
    history = load_history()
    item = next((h for h in history if h.get("screening_id") == screening_id), None)
    if not item:
        result_file = os.path.join(RESULTS_DIR, f"{screening_id}_result.json")
        if os.path.exists(result_file):
            with open(result_file, "r", encoding="utf-8") as f:
                return json.load(f)
        raise HTTPException(status_code=404, detail="Screening result not found.")
    return item


@app.get("/api/report/{screening_id}")
def get_report(screening_id: str):
    """Generate or retrieve HTML screening report."""
    history = load_history()
    item = next((h for h in history if h.get("screening_id") == screening_id), None)
    if not item:
        raise HTTPException(status_code=404, detail="Screening record not found.")

    # Reconstruct ScreeningResult object
    res_obj = ScreeningResult(**item)
    report_path = report_generator.generate_html_report(res_obj, output_dir=REPORTS_DIR)

    with open(report_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    return HTMLResponse(content=html_content)


@app.put("/api/review/{screening_id}")
def submit_review(screening_id: str, review: ReviewRequest):
    """
    Ophthalmologist Human-in-the-loop Review Endpoint.
    Allows a specialist to approve or override AI prediction.
    """
    history = load_history()
    found_idx = next((i for i, h in enumerate(history) if h.get("screening_id") == screening_id), None)
    if found_idx is None:
        raise HTTPException(status_code=404, detail="Screening record not found.")

    record = history[found_idx]
    record["review"] = {
        "status": review.status,
        "reviewer": review.reviewer_id,
        "comments": review.comments,
        "reviewed_at": datetime.now().isoformat(),
        "override_level": review.override_level if review.status == "OVERRIDDEN" else None,
    }

    history[found_idx] = record
    save_history(history)

    return {"message": "Specialist review submitted successfully.", "review": record["review"]}


@app.get("/api/history")
def get_history(search: Optional[str] = None, quality: Optional[str] = None, referable: Optional[bool] = None):
    """Retrieve screening history with optional search and filters."""
    history = load_history()

    filtered = history
    if search:
        search_lower = search.lower()
        filtered = [
            h for h in filtered
            if search_lower in h.get("screening_id", "").lower() or search_lower in h.get("image_id", "").lower()
        ]

    if quality:
        filtered = [
            h for h in filtered
            if h.get("quality", {}).get("status") == quality.upper()
        ]

    if referable is not None:
        filtered = [
            h for h in filtered
            if h.get("prediction", {}).get("referable") == referable
        ]

    return {"count": len(filtered), "history": filtered}


@app.get("/api/metrics")
def get_model_metrics():
    """Retrieve saved evaluation metrics or run evaluation if not present."""
    metrics_path = os.path.join(RESULTS_DIR, "metrics.json")
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            return json.load(f)

    # Run fast evaluation on a sample subset if metrics don't exist yet
    return evaluate_model(results_dir=RESULTS_DIR, num_samples=100)


# Serve built React SPA if present
if os.path.exists(FRONTEND_DIST):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="frontend_assets")

    @app.get("/{full_path:path}")
    def serve_frontend(full_path: str):
        if full_path.startswith("api") or full_path.startswith("static"):
            raise HTTPException(status_code=404)
        file_path = os.path.join(FRONTEND_DIST, full_path)
        if os.path.exists(file_path) and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
