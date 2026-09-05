from pydantic import BaseModel, Field
class TranslationRequest(BaseModel): text:str=Field(min_length=1,max_length=20000); source_language:str='auto'; target_language:str=Field(min_length=2,max_length=20)
class TranslationResponse(BaseModel): translated_text:str; source_language:str; target_language:str; provider:str
