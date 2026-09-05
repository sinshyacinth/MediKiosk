def capabilities(): return {'browser_speech_recognition':True,'browser_speech_synthesis':True,'server_asr':False,'supported_languages':['en-IN','hi-IN','bn-IN','ta-IN','te-IN','mr-IN','gu-IN','kn-IN','ml-IN']}
def accept_transcript(text,language): return {'text':text,'language':language,'provider':'browser-SpeechRecognition'}
