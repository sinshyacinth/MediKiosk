from datetime import datetime, timezone
from uuid import UUID
from sqlalchemy.orm import Session
from app.core.security import create_access_token, hash_password, verify_password
from app.schemas.auth import LoginRequest, RegisterRequest
from database.models import User, Patient
from app.utils.validation import normalize_phone

def register_user(db:Session,data:RegisterRequest)->User:
    phone = normalize_phone(data.phone)
    if phone and db.query(User).filter(User.phone==phone).first(): raise ValueError('PHONE_ALREADY_REGISTERED')
    if data.email and db.query(User).filter(User.email==str(data.email)).first(): raise ValueError('EMAIL_ALREADY_REGISTERED')
    if data.username and db.query(User).filter(User.username==data.username).first(): raise ValueError('USERNAME_ALREADY_REGISTERED')
    if data.abha_id and db.query(Patient).filter(Patient.abha_id==data.abha_id).first(): raise ValueError('ABHA_ALREADY_REGISTERED')
    user=User(username=data.username,phone=phone,email=str(data.email) if data.email else None,password_hash=hash_password(data.password),role='patient',account_status='active')
    db.add(user); db.flush()
    db.add(Patient(user_id=user.id,name=data.name,date_of_birth=data.date_of_birth,gender=data.gender,phone=phone,email=str(data.email) if data.email else None,address=data.address,blood_group=data.blood_group,height_cm=data.height_cm,weight_kg=data.weight_kg,abha_id=data.abha_id))
    db.commit(); db.refresh(user); return user

def find_user_by_identifier(db:Session,method:str,identifier:str):
    method=method.lower()
    identifier = normalize_phone(identifier) if method in ('phone','mobile') else identifier
    if method in ('phone','mobile'): return db.query(User).filter(User.phone==identifier).first()
    if method=='email': return db.query(User).filter(User.email==identifier).first()
    if method in ('user_id','id'):
        try: return db.query(User).filter(User.id==UUID(identifier)).first()
        except ValueError: return None
    if method=='username': return db.query(User).filter(User.username==identifier).first()
    if method=='abha': return db.query(User).join(Patient,Patient.user_id==User.id).filter(Patient.abha_id==identifier).first()
    return None

def authenticate_user(db,data):
    u=find_user_by_identifier(db,data.login_method,data.identifier)
    if not u or u.account_status!='active' or not verify_password(data.password,u.password_hash): return None
    u.last_login=datetime.now(timezone.utc); db.commit(); db.refresh(u); return u

def create_login_token(user): return create_access_token(str(user.id),user.role)
