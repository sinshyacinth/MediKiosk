from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ConsentCreate(BaseModel):
    history_session_id: UUID | None = None
    consent_given: bool
    consent_version: str = Field(min_length=1, max_length=50)
    voice_consent: bool = False
    document_consent: bool = False
    ai_processing_consent: bool = False
    hospital_sharing_consent: bool = False
    abdm_sharing_consent: bool = False


class ConsentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    history_session_id: UUID | None
    consent_given: bool
    consent_version: str
    consent_timestamp: datetime
    voice_consent: bool
    document_consent: bool
    ai_processing_consent: bool
    hospital_sharing_consent: bool
    abdm_sharing_consent: bool
