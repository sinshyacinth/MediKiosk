import base64
import json
from datetime import date, datetime, timezone
from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from app.schemas.document import DocumentResponse
from app.schemas.history import AnswerResponse, HistorySessionResponse
from app.integrations.interoperability.fhir import patient_bundle
from main import app


def test_public_endpoints():
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "healthy"
    assert client.get("/api/test").json()["status"] == "success"
    assert client.get("/api/voice/capabilities").status_code == 200
    languages = client.get("/api/translation/languages").json()["languages"]
    assert "en-IN" in languages and "hi-IN" in languages


def test_orm_response_models_support_sqlalchemy_style_objects():
    now = datetime.now(timezone.utc)
    session = SimpleNamespace(
        id=uuid4(), patient_id=uuid4(), language="en-IN", status="active",
        created_at=now, updated_at=now,
    )
    HistorySessionResponse.model_validate(session)

    answer = SimpleNamespace(
        answer_id=uuid4(), history_session_id=uuid4(), session_question_id=uuid4(),
        answer="yes", answer_type="text", selected_option_ids=None,
        input_mode="text", answered_at=now,
    )
    AnswerResponse.model_validate(answer)

    document = SimpleNamespace(
        document_id=uuid4(), patient_id=uuid4(), history_session_id=uuid4(),
        filename="report.pdf", document_type="medical_document", file_type="application/pdf",
        file_size=10, storage_path="uploads/report.pdf", status="UPLOADED", page_count=1,
        uploaded_at=now, ocr_completed_at=None, error_message=None,
    )
    DocumentResponse.model_validate(document)


def test_fhir_json_attachments_are_base64_encoded():
    patient = SimpleNamespace(id=uuid4(), name="Test Patient", gender="female", date_of_birth=date(2000, 1, 2))
    bundle = patient_bundle(patient, {"chief_complaint": {"description": "fever"}}, {"conversation_summary": "fever"})
    attachment = bundle["entry"][1]["resource"]["content"][0]["attachment"]
    decoded = json.loads(base64.b64decode(attachment["data"]).decode("utf-8"))
    assert decoded["chief_complaint"]["description"] == "fever"
