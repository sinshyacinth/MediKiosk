from uuid import UUID

from pydantic import BaseModel


class SummaryResponse(BaseModel):
    summary_id: UUID
    history_session_id: UUID
    summary_data: dict
    red_flags: list | None
    severity: str | None
    version: int
    model_name: str
    language: str | None
