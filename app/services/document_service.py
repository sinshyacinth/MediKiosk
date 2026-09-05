from database.models import Document, Patient, HistorySession
from uuid import UUID

def owned_session(db,user_id,sid):
    try:uid,s=UUID(str(user_id)),UUID(str(sid))
    except ValueError:return None
    return db.query(HistorySession).join(Patient,Patient.id==HistorySession.patient_id).filter(HistorySession.id==s,Patient.user_id==uid).first()

def list_documents(db,user_id,sid):
    s=owned_session(db,user_id,sid)
    if not s: raise ValueError('HISTORY_SESSION_NOT_FOUND')
    return db.query(Document).filter_by(history_session_id=s.id).order_by(Document.uploaded_at.desc()).all()
