from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.schemas.auth import *
from app.services import auth_service
from database.models import Patient
router=APIRouter(prefix='/auth',tags=['Authentication'])
def public(db,u):
 p=db.query(Patient).filter(Patient.user_id==u.id).first(); return {'id':str(u.id),'role':u.role,'name':p.name if p else '','abha_id':p.abha_id if p else None}
@router.post('/register',response_model=RegisterResponse,status_code=201)
def register(data:RegisterRequest,db:Session=Depends(get_db)):
 try:u=auth_service.register_user(db,data)
 except ValueError as e:
  db.rollback(); code=str(e); msgs={'PHONE_ALREADY_REGISTERED':'Phone number is already registered','EMAIL_ALREADY_REGISTERED':'Email address is already registered','USERNAME_ALREADY_REGISTERED':'Username is already registered','ABHA_ALREADY_REGISTERED':'ABHA ID is already registered'}; raise HTTPException(409,msgs.get(code,'Unable to register user'))
 return {'success':True,'user':public(db,u)}
@router.post('/login',response_model=LoginResponse)
@router.post('/abha/login',response_model=LoginResponse)
def login(data:LoginRequest,db:Session=Depends(get_db)):
 if data.login_method.lower() not in {'phone','email','user_id','id','abha','username','mobile'}: raise HTTPException(400,'Invalid login method')
 u=auth_service.authenticate_user(db,data)
 if not u: raise HTTPException(401,'Invalid login credentials',headers={'WWW-Authenticate':'Bearer'})
 return {'success':True,'access_token':auth_service.create_login_token(u),'token_type':'bearer','expires_in':3600,'user':public(db,u)}
@router.post('/forgot-password',response_model=ForgotPasswordResponse)
def forgot(data:ForgotPasswordRequest): return {'success':True,'message':'If the account exists, password reset instructions will be provided.'}
@router.post('/logout',response_model=LogoutResponse)
def logout(): return {'success':True,'message':'Logout successful'}
