import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class SessionQuestion(Base):
    __tablename__ = "session_questions"

    session_question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    history_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("history_sessions.id", ondelete="RESTRICT"),
        nullable=False
    )

    question_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.question_id", ondelete="SET NULL"),
        nullable=True
    )

    question_text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    information_needed: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    question_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    language: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    required: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    options: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True
    )

    source: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    display_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )