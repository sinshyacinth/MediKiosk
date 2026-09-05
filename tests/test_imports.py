import os
os.environ.setdefault("DATABASE_URL", "postgresql://postgres:password@localhost:5432/medikiosk")
from main import app

def test_app_imports_and_routes():
    paths = set(app.openapi().get("paths", {}))
    assert "/health" in paths and "/api/test" in paths
    expected = [
        "/api/auth/register", "/api/auth/login", "/api/patients/me",
        "/api/consent", "/api/history/sessions", "/api/ai/process",
        "/api/documents/upload", "/api/ocr/{document_id}/process",
        "/api/translation", "/api/voice/capabilities", "/api/doctor/sessions",
        "/api/summary/{session_id}",
    ]
    for route in expected:
        assert route in paths, route
