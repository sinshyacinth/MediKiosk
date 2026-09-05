from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.integrations.interoperability.abdm import abdm_patient_payload
from app.integrations.interoperability.fhir import patient_bundle
from app.schemas.interoperability import InteroperabilityResponse
from app.services.consent_service import has_consent
from app.services.history_service import get_session
from app.services.summary_service import latest
from database.models import ClinicalHistory, Patient

router = APIRouter(prefix="/interoperability", tags=["Interoperability"])


@router.get("/{session_id}/fhir", response_model=InteroperabilityResponse)
def fhir(
    session_id: UUID,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = get_session(db, u["id"], session_id)
    if not session:
        raise HTTPException(404, "History session not found")
    if not has_consent(db, u["id"], session_id, "hospital_sharing_consent"):
        raise HTTPException(403, "Hospital sharing consent is required")
    patient = db.query(Patient).filter(Patient.id == session.patient_id).first()
    history = db.query(ClinicalHistory).filter_by(history_session_id=session.id).first()
    summary = latest(db, session.id)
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


@router.get("/{session_id}/abdm", response_model=InteroperabilityResponse)
def abdm(
    session_id: UUID,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    session = get_session(db, u["id"], session_id)
    if not session:
        raise HTTPException(404, "History session not found")
    if not has_consent(db, u["id"], session_id, "abdm_sharing_consent"):
        raise HTTPException(403, "ABDM sharing consent is required")
    patient = db.query(Patient).filter(Patient.id == session.patient_id).first()
    history = db.query(ClinicalHistory).filter_by(history_session_id=session.id).first()
    summary = latest(db, session.id)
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
