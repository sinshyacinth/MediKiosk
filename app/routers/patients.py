from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.patient import *
from app.services import patient_service
router=APIRouter(prefix='/patients',tags=['Patients'])
@router.post('',response_model=PatientResponse,status_code=201)
def create(data:PatientCreate,u=Depends(get_current_user),db:Session=Depends(get_db)):
 try:return patient_service.create_patient(db,u['id'],data)
 except ValueError as e: db.rollback(); raise HTTPException(409 if str(e)=='PATIENT_ALREADY_EXISTS' else 400,str(e))
@router.get('/me',response_model=PatientResponse)
def me(u=Depends(get_current_user),db:Session=Depends(get_db)):
 p=patient_service.get_patient_by_user_id(db,u['id']);
 if not p: raise HTTPException(404,'Patient profile not found')
 return p
@router.put('/me',response_model=PatientResponse)
def update(data:PatientUpdate,u=Depends(get_current_user),db:Session=Depends(get_db)):
 p=patient_service.get_patient_by_user_id(db,u['id']);
 if not p: raise HTTPException(404,'Patient profile not found')
 return patient_service.update_patient(db,p,data)
