from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import MAX_UPLOAD_MB, UPLOAD_DIR
from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.document import DocumentExtractResponse, DocumentResponse, OCRResponse
from app.services.consent_service import has_consent
from app.services.document_service import list_documents
from app.services.history_service import get_session
from app.services.ocr_service import process_document
from app.services.ai_service import ClinicalAIService
from database.models import Document, OCRResult

router = APIRouter(prefix="/documents", tags=["Documents"])
ALLOWED = {"application/pdf", "image/jpeg", "image/png", "image/webp"}
ai_service = ClinicalAIService()


@router.post("/upload", response_model=DocumentResponse, status_code=201)
async def upload(
    session_id: UUID = Form(...),
    document_type: str = Form("medical_document"),
    file: UploadFile = File(...),
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = get_session(db, u["id"], session_id)
    if not session:
        raise HTTPException(404, "History session not found")
    if not has_consent(db, u["id"], session_id, "document_consent"):
        raise HTTPException(403, "Document processing consent is required")
    if file.content_type not in ALLOWED:
        raise HTTPException(400, f"Unsupported file type: {file.content_type}")

    data = await file.read()
    max_bytes = MAX_UPLOAD_MB * 1024 * 1024
    if len(data) > max_bytes:
        raise HTTPException(413, f"File exceeds {MAX_UPLOAD_MB} MB limit")

    original_name = Path(file.filename or "document").name or "document"
    storage_name = f"{uuid4().hex}_{original_name}"
    folder = UPLOAD_DIR / str(session.patient_id) / str(session.id)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / storage_name
    path.write_bytes(data)

    try:
        document = Document(
            patient_id=session.patient_id,
            history_session_id=session.id,
            filename=original_name,
            document_type=document_type,
            file_type=file.content_type,
            file_size=len(data),
            storage_path=str(path),
            status="UPLOADED",
        )
        db.add(document)
        db.commit()
        db.refresh(document)
    except Exception:
        db.rollback()
        path.unlink(missing_ok=True)
        raise

    try:
        process_document(db, document)
    except Exception:
        # The document remains available with OCR_FAILED status and error_message.
        db.refresh(document)
    return document


@router.get("", response_model=list[DocumentResponse])
def list_for_session(
    session_id: UUID,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return list_documents(db, u["id"], session_id)
    except ValueError:
        raise HTTPException(404, "History session not found")


@router.get("/{document_id}", response_model=DocumentResponse)
def get(document_id: UUID, u=Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document or not get_session(db, u["id"], document.history_session_id):
        raise HTTPException(404, "Document not found")
    return document


@router.post("/{document_id}/extract", response_model=DocumentExtractResponse)
def extract(document_id: UUID, u=Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document:
        raise HTTPException(404, "Document not found")
    if not get_session(db, u["id"], document.history_session_id):
        raise HTTPException(404, "Document not found")
    try:
        row, merged, provider = ai_service.extract_document(db, u["id"], document)
    except ValueError as e:
        code = str(e)
        if code == "DOCUMENT_CONSENT_REQUIRED":
            raise HTTPException(403, "Document processing consent is required")
        if code == "AI_PROCESSING_CONSENT_REQUIRED":
            raise HTTPException(403, "AI processing consent is required")
        raise HTTPException(404, code)
    return {
        "extraction_id": row.extraction_id,
        "document_id": document.document_id,
        "clinical_data": merged,
        "provider": provider,
    }


@router.get("/{document_id}/ocr", response_model=OCRResponse)
def ocr(document_id: UUID, u=Depends(get_current_user), db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.document_id == document_id).first()
    if not document or not get_session(db, u["id"], document.history_session_id):
        raise HTTPException(404, "Document not found")
    result = (
        db.query(OCRResult)
        .filter(OCRResult.document_id == document_id)
        .order_by(OCRResult.created_at.desc())
        .first()
    )
    if not result:
        raise HTTPException(404, "OCR result not found")
    return result
