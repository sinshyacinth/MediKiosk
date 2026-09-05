from datetime import datetime
from uuid import UUID

from pydantic import AliasChoices, BaseModel, ConfigDict, Field


class HistorySessionCreate(BaseModel):
    language: str = Field(min_length=2, max_length=20)


class HistorySessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    patient_id: UUID
    language: str
    status: str
    created_at: datetime
    updated_at: datetime


class ChiefComplaintCreate(BaseModel):
    complaint: str = Field(min_length=1, max_length=4000)
    input_mode: str = Field(default="text", min_length=2, max_length=20)


class ChiefComplaintResponse(BaseModel):
    history_session_id: UUID
    complaint: str
    input_mode: str


class AnswerCreate(BaseModel):
    session_question_id: UUID
    answer: str | None = Field(default=None, validation_alias=AliasChoices("answer", "answer_text"))
    answer_type: str = Field(min_length=1, max_length=30)
    selected_option_ids: list | None = None
    input_mode: str = Field(default="text", min_length=2, max_length=20)


class AnswerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    answer_id: UUID
    history_session_id: UUID
    session_question_id: UUID
    answer: str | None
    answer_type: str
    selected_option_ids: list | None
    input_mode: str
    answered_at: datetime


class NextQuestionResponse(BaseModel):
    completed: bool
    session_question_id: UUID | None = None
    question_id: UUID | None = None
    question_text: str | None = None
    information_needed: str | None = None
    question_type: str | None = None
    language: str | None = None
    required: bool | None = None
    options: list | None = None
    display_order: int | None = None


class HistoryDataResponse(BaseModel):
    session_id: UUID
    clinical_data: dict
