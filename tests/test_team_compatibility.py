from ai.question_engine import QuestionEngine
from ai.clinical_utils import calculate_bmi, normalize_temperature
from ai.clinical_data import merge_clinical_data


def test_teammate_question_engine_one_argument_compatibility_is_preserved():
    engine = QuestionEngine()
    topics = engine.get_relevant_topics({"chief_complaint": {"description": "Abdominal pain"}})
    assert "height" in topics and "weight" in topics


def test_team_clinical_utilities_and_merge():
    assert calculate_bmi(175, 70) == 22.86
    assert normalize_temperature(101, "F") > 37
    merged = merge_clinical_data({"allergies": ["penicillin"]}, {"allergies": ["penicillin", "latex"]})
    assert merged["allergies"] == ["penicillin", "latex"]
