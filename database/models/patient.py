import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Numeric, String, Text, ForeignKey, CheckConstraint, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Patient(Base):
    __tablename__ = "patients"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        unique=True,
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    date_of_birth: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    gender: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    phone: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True
    )

    email: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    address: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    blood_group: Mapped[str | None] = mapped_column(
        String(5),
        nullable=True
    )

    height_cm: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        nullable=True
    )

    weight_kg: Mapped[float | None] = mapped_column(
        Numeric(5, 2),
        nullable=True
    )

    abha_id: Mapped[str | None] = mapped_column(
        String(14),
        unique=True,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "height_cm IS NULL OR height_cm > 0",
            name="check_patient_height_positive"
        ),
        CheckConstraint(
            "weight_kg IS NULL OR weight_kg > 0",
            name="check_patient_weight_positive"
        ),
    )