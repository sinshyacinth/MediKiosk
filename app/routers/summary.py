from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.schemas.summary import SummaryResponse
from app.services.ai_service import ClinicalAIService
from app.services.summary_service import latest
router=APIRouter(prefix='/summary',tags=['Summary']); service=ClinicalAIService()
@router.get('/{session_id}',response_model=SummaryResponse)
def get(session_id:UUID,u=Depends(get_current_user),db:Session=Depends(get_db)):
 from app.services.history_service import get_session
 if not get_session(db,u['id'],session_id):raise HTTPException(404,'History session not found')
 s=latest(db,session_id)
 if not s:raise HTTPException(404,'Summary not found')
 return {'summary_id':s.summary_id,'history_session_id':s.history_session_id,'summary_data':s.summary_data,'red_flags':s.red_flags,'severity':s.severity,'version':s.version,'model_name':s.model_name,'language':s.language}
@router.post('/{session_id}/generate',response_model=SummaryResponse)
def generate(session_id:UUID,u=Depends(get_current_user),db:Session=Depends(get_db)):
 try: result=service.complete(db,u['id'],session_id)
 except ValueError as e:raise HTTPException(404,str(e))
 return get(session_id,u,db)
