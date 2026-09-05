from pydantic import BaseModel, Field
class TranscriptRequest(BaseModel): transcript:str=Field(min_length=1,max_length=20000); language:str='en'; input_mode:str='voice'
class VoiceCapabilities(BaseModel): browser_speech_recognition:bool; browser_speech_synthesis:bool; server_asr:bool; supported_languages:list[str]
