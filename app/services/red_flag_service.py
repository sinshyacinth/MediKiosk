from app.services.ai_service import _fallback_flags, _severity
def detect(data):
    flags=_fallback_flags(data); return {'red_flags':flags,'severity':_severity(flags)}
