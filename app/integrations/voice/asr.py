"""Server-side ASR adapter boundary. The teammate implementation uses browser SpeechRecognition."""
def transcribe(*args,**kwargs): raise RuntimeError('Server ASR is not configured; use browser SpeechRecognition as in the voice teammate implementation.')
