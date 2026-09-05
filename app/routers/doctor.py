from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.dependencies.auth import require_role
from app.dependencies.database import get_db
from database.models import HistorySession,Patient,ClinicalHistory,ClinicalSummary
router=APIRouter(prefix='/doctor',tags=['Doctor'])
@router.get('/patients')
def patients(u=Depends(require_role('doctor','admin')),db:Session=Depends(get_db)):
 return [{'id':str(p.id),'name':p.name,'gender':p.gender,'date_of_birth':p.date_of_birth.isoformat()} for p in db.query(Patient).all()]
@router.get('/sessions')
def sessions(u=Depends(require_role('doctor','admin')),db:Session=Depends(get_db)):
 return [{'session_id':str(s.id),'patient_id':str(s.patient_id),'patient_name':p.name,'language':s.language,'status':s.status} for s,p in db.query(HistorySession,Patient).join(Patient,Patient.id==HistorySession.patient_id).order_by(HistorySession.created_at.desc()).all()]
@router.get('/sessions/{session_id}')
def session(session_id,u=Depends(require_role('doctor','admin')),db:Session=Depends(get_db)):
 s=db.query(HistorySession).filter_by(id=session_id).first()
 if not s:raise HTTPException(404,'History session not found')
 h=db.query(ClinicalHistory).filter_by(history_session_id=s.id).first(); sm=db.query(ClinicalSummary).filter_by(history_session_id=s.id).order_by(ClinicalSummary.version.desc()).first()
 return {'session':{'id':str(s.id),'patient_id':str(s.patient_id),'language':s.language,'status':s.status},'clinical_data':h.clinical_data if h else {},'summary':sm.summary_data if sm else None,'red_flags':sm.red_flags if sm else []}
