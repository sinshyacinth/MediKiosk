from fastapi import APIRouter
from app.schemas.translation import *
from app.services.translation_service import translate
router=APIRouter(prefix='/translation',tags=['Translation'])
@router.post('',response_model=TranslationResponse)
def tr(data:TranslationRequest):
 text,p=translate(data.text,data.source_language,data.target_language); return {'translated_text':text,'source_language':data.source_language,'target_language':data.target_language,'provider':p}
@router.get('/languages')
def languages(): return {'languages':['en-IN','hi-IN','bn-IN','ta-IN','te-IN','mr-IN','gu-IN','kn-IN','ml-IN']}
