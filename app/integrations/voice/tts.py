"""TTS boundary. The teammate implementation uses browser speechSynthesis."""
def synthesize(*args,**kwargs): raise RuntimeError('Server TTS is not configured; use browser speechSynthesis as in the voice teammate implementation.')
