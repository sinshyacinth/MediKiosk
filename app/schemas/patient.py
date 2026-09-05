from datetime import date, datetime
from uuid import UUID
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
class PatientCreate(BaseModel):
    name: str = Field(min_length=1,max_length=150); date_of_birth: date; gender: str=Field(min_length=1,max_length=30)
    phone: str|None=None; email: EmailStr|None=None; address:str|None=None; blood_group:str|None=None
    height_cm: float|None=Field(default=None,gt=0); weight_kg:float|None=Field(default=None,gt=0); abha_id:str|None=None
class PatientUpdate(BaseModel):
    name:str|None=None; date_of_birth:date|None=None; gender:str|None=None; phone:str|None=None; email:EmailStr|None=None
    address:str|None=None; blood_group:str|None=None; height_cm:float|None=Field(default=None,gt=0); weight_kg:float|None=Field(default=None,gt=0); abha_id:str|None=None
class PatientResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True)
    id: UUID; user_id:UUID; name:str; date_of_birth:date; gender:str; phone:str|None; email:str|None; address:str|None; blood_group:str|None; height_cm:Decimal|float|None; weight_kg:Decimal|float|None; abha_id:str|None; created_at:datetime; updated_at:datetime
