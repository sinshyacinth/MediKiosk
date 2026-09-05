import json

from ai.extractor import MediKioskAI
from ai.question_engine import QuestionEngine
from ai.safety import SafetyEngine
from ai.summary import ClinicalSummaryGenerator


class _Response:
    def __init__(self, text):
        self.output_text = text


class _Interactions:
    def __init__(self, text):
        self.text = text
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return _Response(self.text)


class _Client:
    def __init__(self, text):
        self.interactions = _Interactions(text)


def test_extractor_uses_current_interactions_structured_output_contract():
    extractor = MediKioskAI()
    extractor.client = _Client(json.dumps({"chief_complaint": {"description": "fever"}}))
    result = json.loads(extractor.extract("I have fever", "en", {}))
    call = extractor.client.interactions.calls[0]
    assert result["chief_complaint"]["description"] == "fever"
    assert call["model"] == "gemini-3.5-flash-lite"
    assert call["response_format"]["type"] == "text"
    assert call["response_format"]["mime_type"] == "application/json"


def test_question_safety_and_summary_accept_structured_interaction_responses():
    question = QuestionEngine()
    question.client = _Client(json.dumps({"status": "continue", "question": "How long?", "information_needed": "duration"}))
    q = json.loads(question.get_next_question({"chief_complaint": {"description": "fever"}}, [], []))
    assert q["status"] == "continue"

    safety = SafetyEngine()
    safety.client = _Client(json.dumps({"red_flags": []}))
    assert json.loads(safety.check_red_flags({"chief_complaint": {"description": "cough"}}))["red_flags"] == []

    summary = ClinicalSummaryGenerator()
    summary.client = _Client(json.dumps({"patient": {}, "chief_complaint": {}, "symptoms": [], "medical_history": {}, "medications": [], "allergies": [], "family_history": [], "lifestyle": {}, "ocr_information": {}, "complaint_specific_details": {}, "additional_information": "", "missing_information": [], "safety_flags": [], "conversation_summary": ""}))
    result = json.loads(summary.generate_summary({"chief_complaint": {"description": "cough"}}, []))
    assert "conversation_summary" in result
