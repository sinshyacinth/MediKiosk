from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.history import (
    AnswerCreate,
    AnswerResponse,
    ChiefComplaintCreate,
    ChiefComplaintResponse,
    HistoryDataResponse,
    HistorySessionCreate,
    HistorySessionResponse,
    NextQuestionResponse,
)
from app.services import history_service

router = APIRouter(prefix="/history", tags=["History"])


def err(e):
    code = str(e)
    return HTTPException(404 if "NOT_FOUND" in code else 400, code)


@router.post("/sessions", response_model=HistorySessionResponse, status_code=201)
def create(data: HistorySessionCreate, u=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return history_service.create_history_session(db, u["id"], data)
    except ValueError as e:
        db.rollback()
        raise err(e)


@router.get("/sessions", response_model=list[HistorySessionResponse])
def sessions(u=Depends(get_current_user), db: Session = Depends(get_db)):
    return history_service.list_sessions(db, u["id"])


@router.get("/{session_id}", response_model=HistorySessionResponse)
def get(session_id, u=Depends(get_current_user), db: Session = Depends(get_db)):
    s = history_service.get_session(db, u["id"], session_id)
    if not s:
        raise HTTPException(404, "History session not found")
    return s


@router.post("/{session_id}/chief-complaint", response_model=ChiefComplaintResponse)
def complaint(session_id, data: ChiefComplaintCreate, u=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        h = history_service.save_chief_complaint(db, u["id"], session_id, data)
        d = h.clinical_data.get("chief_complaint", {})
        return {
            "history_session_id": h.history_session_id,
            "complaint": d.get("description", ""),
            "input_mode": d.get("input_mode", "text"),
        }
    except ValueError as e:
        db.rollback()
        raise err(e)


@router.post("/{session_id}/answers", response_model=AnswerResponse, status_code=201)
def answer(session_id, data: AnswerCreate, u=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return history_service.save_answer(db, u["id"], session_id, data)
    except ValueError as e:
        db.rollback()
        raise err(e)


@router.get("/{session_id}/answers", response_model=list[AnswerResponse])
def answers(session_id, u=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return history_service.get_answers(db, u["id"], session_id)
    except ValueError as e:
        raise err(e)


@router.get("/{session_id}/next-question", response_model=NextQuestionResponse)
def nextq(session_id, u=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return history_service.next_question(db, u["id"], session_id)
    except ValueError as e:
        raise err(e)


@router.get("/{session_id}/clinical-data", response_model=HistoryDataResponse)
def clinical(session_id, u=Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        return {
            "session_id": session_id,
            "clinical_data": history_service.get_clinical_history(db, u["id"], session_id),
        }
    except ValueError as e:
        raise err(e)
