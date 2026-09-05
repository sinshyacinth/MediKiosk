from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DocumentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: UUID
    patient_id: UUID
    history_session_id: UUID
    filename: str
    document_type: str
    file_type: str
    file_size: int
    storage_path: str
    status: str
    page_count: int | None
    uploaded_at: datetime
    ocr_completed_at: datetime | None
    error_message: str | None


class OCRResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    document_id: UUID
    raw_ocr_text: str | None
    language: str
    page_count: int | None
    ocr_status: str
    error_message: str | None
    created_at: datetime | None


class DocumentExtractResponse(BaseModel):
    extraction_id: UUID
    document_id: UUID
    clinical_data: dict
    provider: str
