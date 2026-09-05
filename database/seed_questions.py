import uuid

from database.database import get_session
from database.models.question import Question


QUESTIONS = [
    {
        "question_text": "What is your main health concern today?",
        "category": "chief_complaint",
        "question_type": "text",
        "language": "en",
        "required": True,
        "sequence": 1,
    },
    {
        "question_text": "When did this problem start?",
        "category": "duration",
        "question_type": "text",
        "language": "en",
        "required": True,
        "sequence": 2,
    },
    {
        "question_text": "How severe is your problem?",
        "category": "severity",
        "question_type": "single_choice",
        "language": "en",
        "options": [
            {"id": "mild", "label": "Mild"},
            {"id": "moderate", "label": "Moderate"},
            {"id": "severe", "label": "Severe"},
        ],
        "required": True,
        "sequence": 3,
    },
    {
        "question_text": "What symptoms are you experiencing?",
        "category": "symptoms",
        "question_type": "text",
        "language": "en",
        "required": True,
        "sequence": 4,
    },
    {
        "question_text": "Do you have any existing medical conditions?",
        "category": "medical_history",
        "question_type": "text",
        "language": "en",
        "required": False,
        "sequence": 5,
    },
    {
        "question_text": "Are you currently taking any medications?",
        "category": "medications",
        "question_type": "text",
        "language": "en",
        "required": False,
        "sequence": 6,
    },
    {
        "question_text": "Do you have any known allergies?",
        "category": "allergies",
        "question_type": "text",
        "language": "en",
        "required": False,
        "sequence": 7,
    },
    {
        "question_text": "Have you had any previous surgeries or hospitalizations?",
        "category": "past_history",
        "question_type": "text",
        "language": "en",
        "required": False,
        "sequence": 8,
    },
    {
        "question_text": "Is there any important family medical history?",
        "category": "family_history",
        "question_type": "text",
        "language": "en",
        "required": False,
        "sequence": 9,
    },
    {
        "question_text": "Do you smoke or consume alcohol?",
        "category": "lifestyle",
        "question_type": "text",
        "language": "en",
        "required": False,
        "sequence": 10,
    },
]


def seed_questions():
    db = get_session()

    try:
        existing_count = db.query(Question).count()

        if existing_count > 0:
            print(f"Questions already exist: {existing_count}")
            return

        for question_data in QUESTIONS:
            question = Question(
                question_id=uuid.uuid4(),
                **question_data
            )
            db.add(question)

        db.commit()

        print(f"Inserted {len(QUESTIONS)} questions successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_questions()