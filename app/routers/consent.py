from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.consent import ConsentCreate, ConsentResponse
from app.services import consent_service

router = APIRouter(prefix="/consent", tags=["Consent"])


@router.post("", response_model=ConsentResponse, status_code=201)
def create(
    data: ConsentCreate,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return consent_service.create_consent(db, u["id"], data)
    except ValueError as e:
        db.rollback()
        code = str(e)
        status = 404 if "NOT_FOUND" in code else 400
        raise HTTPException(status, code)


@router.get("/{session_id}", response_model=ConsentResponse)
def get_for_session(
    session_id: UUID,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = consent_service.latest_for_session(db, u["id"], session_id)
    if not record:
        raise HTTPException(404, "Consent record not found")
    return record
