from app.core.config import GEMINI_API_KEY,GEMINI_MODEL
class GeminiClient:
    def __init__(self):
        if not GEMINI_API_KEY: raise RuntimeError('GEMINI_API_KEY is not configured')
        from google import genai
        self.client=genai.Client(api_key=GEMINI_API_KEY); self.model=GEMINI_MODEL
    def generate_text(self,prompt):
        r=self.client.interactions.create(model=self.model,input=prompt)
        if not getattr(r,'output_text',None): raise RuntimeError('Gemini returned an empty response')
        return r.output_text
