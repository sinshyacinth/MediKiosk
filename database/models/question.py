import uuid

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Question(Base):
    __tablename__ = "questions"

    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    question_text: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    question_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    language: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    options: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True
    )

    required: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    sequence: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True
    )