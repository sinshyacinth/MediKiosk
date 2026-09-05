from fastapi import APIRouter
from app.schemas.voice import *
from app.services.voice_service import capabilities,accept_transcript
router=APIRouter(prefix='/voice',tags=['Voice'])
@router.get('/capabilities',response_model=VoiceCapabilities)
def caps():return capabilities()
@router.post('/transcript')
def transcript(data:TranscriptRequest):return accept_transcript(data.transcript,data.language)
