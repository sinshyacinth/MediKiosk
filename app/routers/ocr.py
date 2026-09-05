from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.ocr import OCRProcessResponse
from app.services.consent_service import has_consent
from app.services.history_service import get_session
from app.services.ocr_service import process_document
from database.models import Document, OCRResult

router = APIRouter(prefix="/ocr", tags=["OCR"])


@router.post("/{document_id}/process", response_model=OCRProcessResponse)
def process(document_id: UUID, u=Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document or not get_session(db, u["id"], document.history_session_id):
        raise HTTPException(404, "Document not found")
    if not has_consent(db, u["id"], document.history_session_id, "document_consent"):
        raise HTTPException(403, "Document processing consent is required")
    try:
        text = process_document(db, document)
        return {"document_id": document.document_id, "status": "success", "text": text}
    except Exception as e:
        return {
            "document_id": document.document_id,
            "status": "error",
            "error": str(e),
        }


@router.get("/{document_id}", response_model=OCRProcessResponse)
def result(document_id: UUID, u=Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document or not get_session(db, u["id"], document.history_session_id):
        raise HTTPException(404, "Document not found")
    result = (
        db.query(OCRResult)
        .filter_by(document_id=document_id)
        .order_by(OCRResult.created_at.desc())
        .first()
    )
    if not result:
        raise HTTPException(404, "OCR result not found")
    return {
        "document_id": document_id,
        "status": result.ocr_status,
        "text": result.raw_ocr_text,
        "error": result.error_message,
    }
