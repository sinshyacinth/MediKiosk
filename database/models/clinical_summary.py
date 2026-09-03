import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class ClinicalSummary(Base):
    __tablename__ = "clinical_summaries"

    summary_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    history_session_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("history_sessions.id", ondelete="RESTRICT"),
        nullable=False
    )

    summary_data: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict
    )

    red_flags: Mapped[list | None] = mapped_column(
        JSONB,
        nullable=True
    )

    severity: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    version: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    model_version: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    prompt_version: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True
    )

    component: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    language: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True
    )

    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )
    __table_args__ = (
        UniqueConstraint(
            "history_session_id",
            "version",
            name="uq_clinical_summary_session_version"
        ),
    )