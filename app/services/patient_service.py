from uuid import UUID
from sqlalchemy.orm import Session
from database.models import Patient

def get_patient_by_user_id(db,user_id):
    try: uid=UUID(str(user_id))
    except ValueError: return None
    return db.query(Patient).filter(Patient.user_id==uid).first()

def create_patient(db,user_id,data):
    if get_patient_by_user_id(db,user_id): raise ValueError('PATIENT_ALREADY_EXISTS')
    p=Patient(user_id=UUID(str(user_id)),**data.model_dump()); db.add(p); db.commit(); db.refresh(p); return p

def update_patient(db,p,data):
    for k,v in data.model_dump(exclude_unset=True).items(): setattr(p,k,v)
    db.commit(); db.refresh(p); return p
