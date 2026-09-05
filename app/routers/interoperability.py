from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.integrations.interoperability.abdm import abdm_patient_payload
from app.integrations.interoperability.fhir import patient_bundle
from app.schemas.interoperability import InteroperabilityResponse
from app.services.consent_service import has_patient_session_consent
from app.services.summary_service import latest
from database.models import ClinicalHistory, HistorySession, Patient

router = APIRouter(
    prefix="/interoperability",
    tags=["Interoperability"],
)


def _get_authorized_session(db: Session, user, session_id: UUID):
    session = (
        db.query(HistorySession)
        .filter(
            HistorySession.id == session_id
        )
        .first()
    )

    if not session:
        return None

    # Patients can access only their own sessions.
    if user["role"] == "patient":
        patient = (
            db.query(Patient)
            .filter(
                Patient.user_id == UUID(str(user["id"]))
            )
            .first()
        )

        if not patient:
            return None

        if session.patient_id != patient.id:
            return None

    # Doctors and admins can access patient sessions.
    if user["role"] not in {
        "patient",
        "doctor",
        "admin",
    }:
        return None

    return session


@router.get(
    "/{session_id}/fhir",
    response_model=InteroperabilityResponse,
)
def fhir(
    session_id: UUID,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = _get_authorized_session(
        db,
        u,
        session_id,
    )

    if not session:
        raise HTTPException(
            404,
            "History session not found",
        )

    if not has_patient_session_consent(
        db,
        session.patient_id,
        session_id,
        "hospital_sharing_consent",
    ):
        raise HTTPException(
            403,
            "Hospital sharing consent is required",
        )

    patient = (
        db.query(Patient)
        .filter(
            Patient.id == session.patient_id
        )
        .first()
    )

    history = (
        db.query(ClinicalHistory)
        .filter(
            ClinicalHistory.history_session_id == session.id
        )
        .first()
    )

    summary = latest(
        db,
        session.id,
    )

    payload = patient_bundle(
        patient,
        history.clinical_data if history else {},
        summary.summary_data if summary else None,
    )

    return {
        "session_id": session.id,
        "format": "FHIR Bundle",
        "consent_required": True,
        "payload": payload,
    }


@router.get(
    "/{session_id}/abdm",
    response_model=InteroperabilityResponse,
)
def abdm(
    session_id: UUID,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = _get_authorized_session(
        db,
        u,
        session_id,
    )

    if not session:
        raise HTTPException(
            404,
            "History session not found",
        )

    if not has_patient_session_consent(
        db,
        session.patient_id,
        session_id,
        "abdm_sharing_consent",
    ):
        raise HTTPException(
            403,
            "ABDM sharing consent is required",
        )

    patient = (
        db.query(Patient)
        .filter(
            Patient.id == session.patient_id
        )
        .first()
    )

    history = (
        db.query(ClinicalHistory)
        .filter(
            ClinicalHistory.history_session_id == session.id
        )
        .first()
    )

    summary = latest(
        db,
        session.id,
    )

    payload = abdm_patient_payload(
        patient,
        history.clinical_data if history else {},
        summary.summary_data if summary else None,
    )

    return {
        "session_id": session.id,
        "format": "ABDM adapter payload",
        "consent_required": True,
        "payload": payload,
    }
