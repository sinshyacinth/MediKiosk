"""
API endpoints for document upload + OCR.

Flow:
  1. Mobile page POSTs the file + session_id  -> POST /api/upload
  2. OCR runs in the background so the request returns instantly
  3. Kiosk polls                              -> GET  /api/status/{session_id}
  4. Once status is "done", extracted text    -> GET  /api/result/{session_id}
     (this is what gets handed off to the AI/ML member's service)
"""

import shutil
from pathlib import Path
from typing import Dict

from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Form, HTTPException

from ocr_processor import extract_text

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# In-memory session store. Resets on server restart -- fine for now,
# swap for a real DB once the backend team's storage layer is ready.
sessions: Dict[str, dict] = {}

ALLOWED_TYPES = {"application/pdf", "image/jpeg", "image/png"}


@router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks,
    session_id: str = Form(...),
    file: UploadFile = File(...),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}")

    session_dir = UPLOAD_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(file.filename).suffix or ""
    saved_path = session_dir / f"document{extension}"

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    sessions[session_id] = {
        "status": "uploaded",
        "file_path": str(saved_path),
        "extracted_text": None,
        "error": None,
    }

    background_tasks.add_task(run_ocr, session_id, str(saved_path))

    return {"session_id": session_id, "status": "uploaded"}


def run_ocr(session_id: str, file_path: str) -> None:
    sessions[session_id]["status"] = "processing"
    try:
        text = extract_text(file_path)
        sessions[session_id]["extracted_text"] = text
        sessions[session_id]["status"] = "done"
    except Exception as exc:  # noqa: BLE001 -- want to surface any failure to the kiosk
        sessions[session_id]["status"] = "error"
        sessions[session_id]["error"] = str(exc)


@router.get("/status/{session_id}")
def get_status(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(404, "No document found for this session yet.")
    return {
        "session_id": session_id,
        "status": session["status"],
        "error": session["error"],
    }


@router.get("/result/{session_id}")
def get_result(session_id: str):
    session = sessions.get(session_id)
    if not session:
        raise HTTPException(404, "No document found for this session yet.")
    if session["status"] != "done":
        raise HTTPException(409, f"OCR not finished yet (status: {session['status']})")
    return {"session_id": session_id, "extracted_text": session["extracted_text"]}
