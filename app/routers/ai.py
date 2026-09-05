from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.ai import (
    AICompleteRequest,
    AICorrectionRequest,
    AIProcessRequest,
    AIProcessResponse,
    AIRedFlagResponse,
)
from app.services.ai_service import ClinicalAIService

router = APIRouter(prefix="/ai", tags=["Clinical AI"])
service = ClinicalAIService()


def _error(exc: ValueError):
    code = str(exc)
    if code.endswith("CONSENT_REQUIRED"):
        return HTTPException(403, code.replace("_", " ").title())
    if "NOT_FOUND" in code:
        return HTTPException(404, code)
    return HTTPException(400, code)


@router.post("/process", response_model=AIProcessResponse)
def process(
    data: AIProcessRequest,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return service.process(
            db,
            u["id"],
            data.session_id,
            data.response,
            data.language or "en",
            data.input_mode,
        )
    except ValueError as e:
        raise _error(e)


@router.post("/complete")
def complete(
    data: AICompleteRequest,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return service.complete(db, u["id"], data.session_id)
    except ValueError as e:
        raise _error(e)


@router.post("/red-flags", response_model=AIRedFlagResponse)
def flags(
    data: AICompleteRequest,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return service.red_flags(db, u["id"], data.session_id)
    except ValueError as e:
        raise _error(e)


@router.post("/correct")
def correct(
    data: AICorrectionRequest,
    u=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return service.correct(db, u["id"], data)
    except ValueError as e:
        raise _error(e)
