from uuid import UUID
from sqlalchemy.orm import Session
from database.models import Patient, HistorySession, ClinicalHistory, Question, SessionQuestion, Answer

def _uuid(x):
    try:return UUID(str(x))
    except (ValueError,TypeError):return None

def get_patient_by_user_id(db,user_id):
    uid=_uuid(user_id); return db.query(Patient).filter(Patient.user_id==uid).first() if uid else None

def get_session(db,user_id,session_id):
    uid,sid=_uuid(user_id),_uuid(session_id)
    if not uid or not sid:return None
    return db.query(HistorySession).join(Patient,Patient.id==HistorySession.patient_id).filter(HistorySession.id==sid,Patient.user_id==uid).first()

def create_history_session(db,user_id,data):
    p=get_patient_by_user_id(db,user_id)
    if not p: raise ValueError('PATIENT_NOT_FOUND')
    s=HistorySession(patient_id=p.id,language=data.language,status='active'); db.add(s); db.flush()
    h=ClinicalHistory(history_session_id=s.id,clinical_data={
        "patient":{"patient_id":str(p.id)},
        "session":{"language":data.language,"input_sources":[]},
    }); db.add(h); db.commit(); db.refresh(s); return s

def list_sessions(db,user_id):
    uid=_uuid(user_id)
    if not uid: return []
    return (db.query(HistorySession).join(Patient,Patient.id==HistorySession.patient_id)
            .filter(Patient.user_id==uid).order_by(HistorySession.created_at.desc()).all())

def save_chief_complaint(db,user_id,sid,data):
    s=get_session(db,user_id,sid)
    if not s: raise ValueError('HISTORY_SESSION_NOT_FOUND')
    h=db.query(ClinicalHistory).filter(ClinicalHistory.history_session_id==s.id).first()
    if not h: h=ClinicalHistory(history_session_id=s.id,clinical_data={}); db.add(h)
    d=dict(h.clinical_data or {}); cc=d.get('chief_complaint') if isinstance(d.get('chief_complaint'),dict) else {}
    cc['description']=data.complaint; cc['input_mode']=data.input_mode; d['chief_complaint']=cc; h.clinical_data=d
    db.commit(); db.refresh(h); return h

def prepare_session_questions(db,s):
    qs=db.query(Question).filter(Question.language==s.language,Question.is_active.is_(True)).order_by(Question.sequence).all()
    # If exact language has no seed, fall back to English so sessions remain usable.
    if not qs and s.language!='en': qs=db.query(Question).filter(Question.language=='en',Question.is_active.is_(True)).order_by(Question.sequence).all()
    for q in qs:
        exists=db.query(SessionQuestion).filter(SessionQuestion.history_session_id==s.id,SessionQuestion.question_id==q.question_id).first()
        if not exists: db.add(SessionQuestion(history_session_id=s.id,question_id=q.question_id,question_text=q.question_text,information_needed=q.category,question_type=q.question_type,language=s.language,required=q.required,options=q.options,source='system',display_order=q.sequence))
    db.commit()

def save_answer(db,user_id,sid,data):
    s=get_session(db,user_id,sid)
    if not s: raise ValueError('HISTORY_SESSION_NOT_FOUND')
    q=db.query(SessionQuestion).filter(
        SessionQuestion.history_session_id==s.id,
        SessionQuestion.session_question_id==data.session_question_id,
    ).first()
    if not q: raise ValueError('SESSION_QUESTION_NOT_FOUND')

    payload = data.model_dump()
    a=Answer(history_session_id=s.id,**payload)
    db.add(a)

    # Keep the durable clinical-history JSON in sync with the answer table.
    # Store the raw interview answer with its topic/question so downstream AI,
    # summary, doctor and export services can use it without inventing structure.
    h=db.query(ClinicalHistory).filter(
        ClinicalHistory.history_session_id==s.id
    ).first()
    if not h:
        h=ClinicalHistory(history_session_id=s.id, clinical_data={})
        db.add(h)
        db.flush()

    clinical = dict(h.clinical_data or {})
    interview_answers = clinical.get('interview_answers')
    if not isinstance(interview_answers, list):
        interview_answers = []

    answer_value = data.answer
    if answer_value is not None and str(answer_value).strip():
        record = {
            'session_question_id': str(q.session_question_id),
            'question_id': str(q.question_id) if q.question_id else None,
            'question': q.question_text,
            'information_needed': q.information_needed,
            'answer': str(answer_value),
            'answer_type': data.answer_type,
            'input_mode': data.input_mode,
        }
        interview_answers.append(record)
        clinical['interview_answers'] = interview_answers

        # Reflect simple canonical fields where the schema already defines them.
        topic = (q.information_needed or '').strip().lower()
        if topic in {'chief_complaint', 'duration', 'severity'}:
            cc = clinical.get('chief_complaint')
            if not isinstance(cc, dict):
                cc = {}
            if topic == 'chief_complaint':
                cc['description'] = str(answer_value)
            else:
                cc[topic] = str(answer_value)
            cc.setdefault('input_mode', data.input_mode)
            clinical['chief_complaint'] = cc

    h.clinical_data = clinical
    db.commit()
    db.refresh(a)
    return a


def _topic_already_collected(clinical_data, topic):
    if not topic:
        return False
    topic = str(topic).strip().lower()
    if topic == 'chief_complaint':
        cc = clinical_data.get('chief_complaint', {})
        return isinstance(cc, dict) and bool(str(cc.get('description', '')).strip())
    if topic == 'duration':
        cc = clinical_data.get('chief_complaint', {})
        return isinstance(cc, dict) and bool(cc.get('duration'))
    if topic == 'severity':
        cc = clinical_data.get('chief_complaint', {})
        return isinstance(cc, dict) and cc.get('severity') is not None
    return False

def get_answers(db,user_id,sid):
    s=get_session(db,user_id,sid)
    if not s: raise ValueError('HISTORY_SESSION_NOT_FOUND')
    return db.query(Answer).filter(Answer.history_session_id==s.id).order_by(Answer.answered_at).all()

def next_question(db,user_id,sid):
    s=get_session(db,user_id,sid)
    if not s: raise ValueError('HISTORY_SESSION_NOT_FOUND')
    prepare_session_questions(db,s)
    answered={a.session_question_id for a in db.query(Answer).filter(Answer.history_session_id==s.id).all()}
    history_row=db.query(ClinicalHistory).filter(ClinicalHistory.history_session_id==s.id).first()
    clinical_data=dict(history_row.clinical_data or {}) if history_row else {}
    q=db.query(SessionQuestion).filter(SessionQuestion.history_session_id==s.id).order_by(SessionQuestion.display_order).all()
    q=next((
        x for x in q
        if x.session_question_id not in answered
        and not _topic_already_collected(clinical_data, x.information_needed)
    ),None)
    if not q:
        if s.status!='completed': s.status='completed'; db.commit()
        return {'completed':True,'session_question_id':None,'question_id':None,'question_text':None,'information_needed':None,'question_type':None,'language':None,'required':None,'options':None,'display_order':None}
    return {'completed':False,'session_question_id':q.session_question_id,'question_id':q.question_id,'question_text':q.question_text,'information_needed':q.information_needed,'question_type':q.question_type,'language':q.language,'required':q.required,'options':q.options,'display_order':q.display_order}

def get_clinical_history(db,user_id,sid):
    s=get_session(db,user_id,sid)
    if not s: raise ValueError('HISTORY_SESSION_NOT_FOUND')
    h=db.query(ClinicalHistory).filter(ClinicalHistory.history_session_id==s.id).first()
    return h.clinical_data if h else {}
