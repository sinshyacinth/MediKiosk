import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class PatientCorrection(Base):
    __tablename__ = "patient_corrections"

    correction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    history_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("history_sessions.id", ondelete="RESTRICT"),
        nullable=False
    )

    ai_extraction_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ai_extractions.extraction_id", ondelete="RESTRICT"),
        nullable=False
    )

    field_path: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    original_value: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )

    corrected_value: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )

    corrected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )