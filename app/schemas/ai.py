from uuid import UUID

from pydantic import BaseModel, Field


class AIProcessRequest(BaseModel):
    session_id: UUID
    response: str = Field(min_length=1, max_length=10000)
    language: str | None = None
    input_mode: str = Field(default="text", min_length=2, max_length=20)


class AIProcessResponse(BaseModel):
    status: str
    clinical_data: dict
    next_question: str | None = None
    information_needed: str | None = None


class AICompleteRequest(BaseModel):
    session_id: UUID


class AIRedFlagResponse(BaseModel):
    red_flags: list
    severity: str


class AICorrectionRequest(BaseModel):
    session_id: UUID
    extraction_id: UUID
    field_path: str = Field(min_length=1, max_length=300)
    corrected_value: object
