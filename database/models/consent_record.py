import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class ConsentRecord(Base):
    __tablename__ = "consent_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patients.id", ondelete="RESTRICT"),
        nullable=False
    )

    history_session_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("history_sessions.id", ondelete="RESTRICT"),
        nullable=True
    )

    consent_given: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False
    )

    consent_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    consent_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    voice_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    document_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    ai_processing_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    hospital_sharing_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )

    abdm_sharing_consent: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False
    )