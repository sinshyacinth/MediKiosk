from uuid import UUID
from pydantic import BaseModel
class OCRProcessResponse(BaseModel): document_id:UUID; status:str; text:str|None=None; error:str|None=None
