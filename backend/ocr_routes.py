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
import uuid
from pathlib import Path
from typing import Dict

from fastapi import APIRouter, BackgroundTasks, UploadFile, File, Form, HTTPException

from ocr_processor import extract_text
from db import get_db, OCRResult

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
    document_id: str = Form(...),  # created by the main backend when the document row is inserted
    file: UploadFile = File(...),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}")

    # document_id arrives as a plain string over the form field -- the DB
    # column is UUID type, so we validate/convert it here rather than at
    # insert time, so a bad ID fails fast with a clear error.
    try:
        document_uuid = uuid.UUID(document_id)
    except ValueError:
        raise HTTPException(400, "document_id must be a valid UUID")

    session_dir = UPLOAD_DIR / session_id
    session_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(file.filename).suffix or ""
    saved_path = session_dir / f"document{extension}"

    with saved_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    sessions[session_id] = {
        "document_id": document_uuid,
        "status": "uploaded",
        "file_path": str(saved_path),
        "extracted_text": None,
        "error": None,
    }

    background_tasks.add_task(run_ocr, session_id, document_uuid, str(saved_path))

    return {"session_id": session_id, "document_id": str(document_uuid), "status": "uploaded"}


def run_ocr(session_id: str, document_id: uuid.UUID, file_path: str) -> None:
    sessions[session_id]["status"] = "processing"
    try:
        text, method = extract_text(file_path)
        sessions[session_id]["extracted_text"] = text
        sessions[session_id]["ocr_method"] = method
        sessions[session_id]["status"] = "done"

        _save_ocr_result(
            document_id=document_id,
            raw_ocr_text=text,
            ocr_status="success",
            error_message=None,
        )

    except Exception as exc:  # noqa: BLE001 -- want to surface any failure to the kiosk
        sessions[session_id]["status"] = "error"
        sessions[session_id]["error"] = str(exc)

        _save_ocr_result(
            document_id=document_id,
            raw_ocr_text=None,
            ocr_status="error",
            error_message=str(exc),
        )


def _save_ocr_result(
    document_id: uuid.UUID,
    raw_ocr_text: str | None,
    ocr_status: str,
    error_message: str | None,
) -> None:
    """Writes one row into ocr_results, linked to the document via document_id.

    Only writes the columns confirmed with the DB team: document_id,
    raw_ocr_text, ocr_status, error_message. created_at is handled by the
    model itself (matches what "processed_at" would have tracked anyway).
    """
    with get_db() as db:
        result = OCRResult(
            document_id=document_id,
            raw_ocr_text=raw_ocr_text,
            ocr_status=ocr_status,
            error_message=error_message,
        )
        db.add(result)
        db.commit()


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
