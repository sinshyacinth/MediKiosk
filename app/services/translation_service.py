import os

def translate(text,source,target):
    if source.lower() in ('auto',target.lower()): return text,'identity'
    key=os.getenv('GEMINI_API_KEY')
    if not key:return text,'identity_fallback'
    try:
        from google import genai
        c=genai.Client(api_key=key); r=c.interactions.create(model=os.getenv('GEMINI_MODEL','gemini-3.5-flash-lite'),input=f'Translate to {target}. Return only translation.\n{text}')
        return r.output_text,'gemini'
    except Exception:return text,'identity_fallback'
