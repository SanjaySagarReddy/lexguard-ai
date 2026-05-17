"""LexGuard API — FastAPI backend for contract intelligence."""

import os
import uuid
import asyncio
import traceback
from datetime import datetime
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from dotenv import load_dotenv

load_dotenv()

from services.parser import parse_document
from services.extractor import extract_clauses
from services.scorer import compute_risk_score
from services.reporter import generate_report_html

# ── App Setup ──────────────────────────────────────────────────────────────────

app = FastAPI(
    title="LexGuard API",
    description="AI-powered contract intelligence — risk assessment & clause analysis",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── In-Memory Job Store ────────────────────────────────────────────────────────
# In production, this would be Firestore. For hackathon, dict is fine.

jobs: dict = {}


# ── API Routes ─────────────────────────────────────────────────────────────────


@app.get("/")
async def root():
    return {
        "service": "LexGuard API",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "POST /analyze": "Upload and analyze a contract",
            "GET /status/{job_id}": "Check analysis progress",
            "GET /report/{job_id}": "Get completed analysis results",
            "GET /report/{job_id}/html": "Get PDF-ready HTML report",
            "GET /jobs": "List all completed analysis jobs",
            "POST /compare": "Compare two analyzed contracts",
        },
    }

@app.get("/jobs")
async def list_jobs():
    """List all completed jobs so users can easily select them for comparison."""
    completed = []
    for j_id, job in jobs.items():
        if job["status"] == "complete":
            completed.append({
                "job_id": j_id,
                "filename": job["filename"],
                "created_at": job["created_at"],
                "contract_type": job["contract_type"]
            })
    return sorted(completed, key=lambda x: x["created_at"], reverse=True)


@app.post("/analyze")
async def analyze_document(
    file: UploadFile = File(...),
    contract_type: Optional[str] = Form(None),
    background_tasks: BackgroundTasks = BackgroundTasks(),
):
    """Accept a document upload, return job_id immediately, process in background."""
    # Validate file type
    allowed_extensions = (".pdf", ".docx", ".txt")
    if not file.filename.lower().endswith(allowed_extensions):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}",
        )

    # Validate file size (max 20MB)
    content = await file.read()
    if len(content) > 20 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum 20MB.")

    job_id = str(uuid.uuid4())

    # Save file to disk
    os.makedirs("uploads", exist_ok=True)
    file_path = os.path.join("uploads", f"{job_id}_{file.filename}")
    with open(file_path, "wb") as f:
        f.write(content)

    # Initialize job status
    jobs[job_id] = {
        "job_id": job_id,
        "status": "processing",
        "progress": 0,
        "filename": file.filename,
        "contract_type": contract_type,
        "created_at": datetime.now().isoformat(),
        "steps": [],
        "clauses_found": [],
        "result": None,
        "error": None,
    }

    # Process in background
    background_tasks.add_task(process_document, job_id, content, file.filename)

    return {"job_id": job_id, "status": "processing"}


@app.get("/status/{job_id}")
async def get_status(job_id: str):
    """Poll for analysis progress."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[job_id]
    return {
        "job_id": job_id,
        "status": job["status"],
        "progress": job["progress"],
        "steps": job["steps"],
        "clauses_found": job["clauses_found"],
        "filename": job["filename"],
        "error": job["error"],
    }


@app.get("/report/{job_id}")
async def get_report(job_id: str):
    """Get the completed analysis result."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[job_id]

    if job["status"] == "processing":
        return {
            "status": "processing",
            "progress": job["progress"],
            "message": "Analysis still in progress. Please poll /status/{job_id}.",
        }

    if job["status"] == "error":
        raise HTTPException(status_code=500, detail=job["error"])

    return {
        "status": "complete",
        "job_id": job_id,
        "filename": job["filename"],
        "created_at": job["created_at"],
        "result": job["result"],
    }


@app.get("/report/{job_id}/html", response_class=HTMLResponse)
async def get_report_html(job_id: str):
    """Get the analysis as a formatted HTML report (for PDF export)."""
    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs[job_id]
    if job["status"] != "complete":
        raise HTTPException(status_code=400, detail="Analysis not yet complete")

    html = generate_report_html(job["result"])
    return HTMLResponse(content=html)


@app.post("/compare")
async def compare_contracts(job_id_1: str = Form(...), job_id_2: str = Form(...)):
    """Compare two analyzed contracts side by side."""
    if job_id_1 not in jobs or job_id_2 not in jobs:
        raise HTTPException(status_code=404, detail="One or both job IDs not found")

    j1 = jobs[job_id_1]
    j2 = jobs[job_id_2]

    if j1["status"] != "complete" or j2["status"] != "complete":
        raise HTTPException(
            status_code=400, detail="Both analyses must be complete before comparing"
        )

    r1 = j1["result"]
    r2 = j2["result"]

    # Build clause-by-clause comparison by category
    comparison = {
        "contract_a": {
            "filename": j1["filename"],
            "overall_score": r1["summary"].get("overall_risk_score", 0),
            "overall_level": r1["summary"].get("overall_risk_level", "neutral"),
        },
        "contract_b": {
            "filename": j2["filename"],
            "overall_score": r2["summary"].get("overall_risk_score", 0),
            "overall_level": r2["summary"].get("overall_risk_level", "neutral"),
        },
        "category_comparison": _build_category_comparison(r1, r2),
        "recommendation": _compare_recommendation(r1, r2, j1["filename"], j2["filename"]),
    }

    return comparison


# ── Background Processing ──────────────────────────────────────────────────────


async def process_document(job_id: str, content: bytes, filename: str):
    """Main processing pipeline — runs in background."""
    try:
        # Step 1: Parse document
        _update_job(job_id, 10, "parsing", "Parsing document...")
        await asyncio.sleep(0.1)  # Allow status update to propagate

        text = parse_document(content, filename)
        word_count = len(text.split())
        _update_job(
            job_id, 25, "parsed", f"Text extracted — {word_count:,} words"
        )

        # Step 2: Extract clauses with Gemini
        _update_job(job_id, 30, "extracting", "AI analyzing clauses...")
        
        # Run the blocking Gemini call in a thread pool
        loop = asyncio.get_event_loop()
        extraction_result = await loop.run_in_executor(None, extract_clauses, text)

        clauses = extraction_result.get("clauses", [])
        summary = extraction_result.get("summary", {})
        _update_job(
            job_id,
            70,
            "extracted",
            f"{len(clauses)} clauses identified",
            clauses_preview=clauses[:3],
        )

        # Step 3: Compute risk scores
        _update_job(job_id, 80, "scoring", "Computing risk scores...")
        risk_breakdown = compute_risk_score(clauses)
        _update_job(job_id, 90, "scored", "Risk scoring complete")

        # Step 4: Finalize
        _update_job(job_id, 95, "finalizing", "Building report...")

        result = {
            "clauses": clauses,
            "summary": summary,
            "risk_breakdown": risk_breakdown,
            "word_count": word_count,
        }

        jobs[job_id]["result"] = result
        jobs[job_id]["status"] = "complete"
        jobs[job_id]["progress"] = 100
        jobs[job_id]["steps"].append(
            {"step": "complete", "message": "Analysis complete", "timestamp": datetime.now().isoformat()}
        )

    except Exception as e:
        print(f"Error processing job {job_id}: {traceback.format_exc()}")
        jobs[job_id]["status"] = "error"
        jobs[job_id]["error"] = str(e)
        jobs[job_id]["steps"].append(
            {"step": "error", "message": str(e), "timestamp": datetime.now().isoformat()}
        )


def _update_job(
    job_id: str,
    progress: int,
    step: str,
    message: str,
    clauses_preview: list = None,
):
    """Update job status in the store."""
    jobs[job_id]["progress"] = progress
    jobs[job_id]["steps"].append(
        {"step": step, "message": message, "timestamp": datetime.now().isoformat()}
    )
    if clauses_preview:
        jobs[job_id]["clauses_found"] = clauses_preview


def _build_category_comparison(r1: dict, r2: dict) -> list:
    """Build a category-by-category comparison of two analyses."""
    cats_a = {}
    for c in r1.get("clauses", []):
        cat = c.get("category", "other")
        if cat not in cats_a:
            cats_a[cat] = []
        cats_a[cat].append(c.get("risk_score", 0))

    cats_b = {}
    for c in r2.get("clauses", []):
        cat = c.get("category", "other")
        if cat not in cats_b:
            cats_b[cat] = []
        cats_b[cat].append(c.get("risk_score", 0))

    all_cats = set(list(cats_a.keys()) + list(cats_b.keys()))
    comparison = []
    for cat in sorted(all_cats):
        score_a = round(sum(cats_a.get(cat, [0])) / max(len(cats_a.get(cat, [0])), 1))
        score_b = round(sum(cats_b.get(cat, [0])) / max(len(cats_b.get(cat, [0])), 1))
        better = "A" if score_a < score_b else "B" if score_b < score_a else "Equal"
        comparison.append(
            {
                "category": cat.replace("_", " ").title(),
                "score_a": score_a,
                "score_b": score_b,
                "better": better,
            }
        )
    return sorted(comparison, key=lambda x: abs(x["score_a"] - x["score_b"]), reverse=True)


def _compare_recommendation(r1: dict, r2: dict, name_a: str, name_b: str) -> str:
    """Generate a recommendation comparing two contracts."""
    score_a = r1.get("summary", {}).get("overall_risk_score", 50)
    score_b = r2.get("summary", {}).get("overall_risk_score", 50)
    diff = abs(score_a - score_b)

    if diff < 5:
        return f"Both contracts have similar risk levels (scores {score_a} vs {score_b})."
    elif score_a < score_b:
        return f"{name_a} is significantly safer (score {score_a} vs {score_b}). Consider choosing {name_a}."
    else:
        return f"{name_b} is significantly safer (score {score_b} vs {score_a}). Consider choosing {name_b}."
