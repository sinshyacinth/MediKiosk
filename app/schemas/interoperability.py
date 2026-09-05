from uuid import UUID

from pydantic import BaseModel


class InteroperabilityResponse(BaseModel):
    session_id: UUID
    format: str
    consent_required: bool
    payload: dict
