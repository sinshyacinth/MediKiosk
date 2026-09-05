from uuid import UUID
from pydantic import BaseModel
class DoctorSession(BaseModel): session_id:UUID; patient_id:UUID; patient_name:str; language:str; status:str
