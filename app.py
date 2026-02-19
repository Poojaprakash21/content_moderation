"""
FastAPI application: content moderation REST API.
Endpoints for text, image, and video moderation.
"""

import os
import shutil
import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel

import config
from database import init_db, get_connection
from pipeline.controller import moderate_text, moderate_image, moderate_video


from fastapi.middleware.cors import CORSMiddleware


# ─── Lifespan ────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup."""
    init_db()
    print("[App] Content Moderation API started.")
    print(f"[App] AI_ENABLED={config.AI_ENABLED}, USE_GROQ={config.USE_GROQ}")
    yield
    print("[App] Shutting down.")


# ─── App ─────────────────────────────────────────────────────────────────────

app = FastAPI(
    title="Content Moderation API",
    description="Local-first multi-modal content moderation backend",
    version="1.0.0",
    lifespan=lifespan,
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Models ──────────────────────────────────────────────────────────────────

class TextInput(BaseModel):
    text: str


# ─── Endpoints ───────────────────────────────────────────────────────────────

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "ai_enabled": config.AI_ENABLED,
        "use_groq": config.USE_GROQ,
        "trace_save_json": config.TRACE_SAVE_JSON,
    }

@app.get("/stats")
def get_stats():
    """Fetch moderation statistics."""
    conn = get_connection()
    cursor = conn.cursor()
    
    total = cursor.execute("SELECT COUNT(*) FROM uploads").fetchone()[0]
    approved = cursor.execute("SELECT COUNT(*) FROM moderation_results WHERE final_status = 'approved'").fetchone()[0]
    review = cursor.execute("SELECT COUNT(*) FROM moderation_results WHERE final_status = 'review'").fetchone()[0]
    rejected = cursor.execute("SELECT COUNT(*) FROM moderation_results WHERE final_status = 'rejected'").fetchone()[0]
    
    conn.close()
    
    return {
        "total_uploads": total,
        "approved": approved,
        "review": review,
        "rejected": rejected,
        "rejection_rate": round(rejected / total, 4) if total > 0 else 0
    }


@app.post("/moderate/text")
def moderate_text_endpoint(body: TextInput):
    """
    Moderate text content.
    Body: {"text": "your text here"}
    """
    if not body.text or not body.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")

    result = moderate_text(body.text.strip())
    return JSONResponse(content=result)


@app.post("/moderate/image")
async def moderate_image_endpoint(file: UploadFile = File(...)):
    """
    Moderate an uploaded image file.
    Accepts: JPEG, PNG, GIF, WEBP
    """
    allowed_types = {"image/jpeg", "image/png", "image/gif", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image type: {file.content_type}. Allowed: {allowed_types}",
        )

    # Save uploaded file
    save_path = os.path.join(config.UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    result = moderate_image(save_path)
    return JSONResponse(content=result)


@app.post("/moderate/video")
async def moderate_video_endpoint(file: UploadFile = File(...)):
    """
    Moderate an uploaded video file.
    Accepts: MP4, AVI, MOV, MKV, WEBM
    """
    allowed_types = {
        "video/mp4", "video/avi", "video/quicktime",
        "video/x-matroska", "video/webm", "video/x-msvideo",
    }
    # Be lenient with content type detection
    if file.content_type and file.content_type not in allowed_types:
        # Check by extension as fallback
        ext = os.path.splitext(file.filename or "")[1].lower()
        if ext not in {".mp4", ".avi", ".mov", ".mkv", ".webm"}:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported video type: {file.content_type}",
            )

    save_path = os.path.join(config.UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    result = moderate_video(save_path)
    return JSONResponse(content=result)


@app.get("/results/{upload_id}")
def get_result(upload_id: int):
    """Fetch moderation result for a given upload_id."""
    conn = get_connection()
    cursor = conn.cursor()

    upload = cursor.execute(
        "SELECT * FROM uploads WHERE id = ?", (upload_id,)
    ).fetchone()

    if not upload:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Upload {upload_id} not found")

    result = cursor.execute(
        "SELECT * FROM moderation_results WHERE upload_id = ?", (upload_id,)
    ).fetchone()

    conn.close()

    res = dict(result) if result else {}
    # Synthesize decision_source for older records if needed
    if res:
        if res.get('rule_flag') and res.get('ai_flag'):
            res['decision_source'] = 'hybrid'
        elif res.get('ai_flag'):
            res['decision_source'] = 'ai'
        else:
            res['decision_source'] = 'rule'

    return {
        "upload": dict(upload),
        "moderation_result": res if result else None,
    }


@app.get("/trace/{upload_id}")
def get_trace(upload_id: int):
    """Fetch full trace JSON for a given upload_id."""
    trace_path = os.path.join(config.TRACE_DIR, f"upload_{upload_id}.json")

    if not os.path.exists(trace_path):
        # Try to return from DB stage logs
        conn = get_connection()
        logs = cursor = conn.execute(
            "SELECT * FROM stage_logs WHERE upload_id = ?", (upload_id,)
        ).fetchall()
        conn.close()

        if not logs:
            raise HTTPException(status_code=404, detail=f"Trace for upload {upload_id} not found")

        return {"upload_id": upload_id, "stages": [dict(log) for log in logs]}

    return FileResponse(trace_path, media_type="application/json")


@app.get("/uploads")
def list_uploads(limit: int = 20):
    """List recent uploads with their moderation results."""
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT u.id, u.type, u.upload_time, mr.final_status, mr.confidence, mr.rule_flag, mr.ai_flag
        FROM uploads u
        LEFT JOIN moderation_results mr ON u.id = mr.upload_id
        ORDER BY u.id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    
    uploads = []
    for r in rows:
        d = dict(r)
        if d.get('rule_flag') and d.get('ai_flag'):
            d['decision_source'] = 'hybrid'
        elif d.get('ai_flag'):
            d['decision_source'] = 'ai'
        else:
            d['decision_source'] = 'rule'
        uploads.append(d)
        
    return {"uploads": uploads}
