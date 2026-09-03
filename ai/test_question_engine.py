from question_engine import QuestionEngine
import json


# Create the question engine
engine = QuestionEngine()


# Example clinical information
clinical_data = {
    "patient": {
        "patient_id": "",
        "age": 25,
        "gender": "Female",
        "height_cm": 160,
        "weight_kg": 60
    },

    "session": {
        "language": "Hinglish",
        "input_sources": ["patient_interaction"]
    },

    "chief_complaint": {
        "description": "Abdominal pain",
        "duration": "3 days",
        "severity": None
    },

    "symptoms": [
        {
            "name": "Nausea",
            "duration": "2 days",
            "severity": None,
            "status": "ongoing"
        }
    ],

    "medical_history": {
        "conditions": [],
        "previous_surgeries": [],
        "previous_hospitalizations": []
    },

    "medications": [],

    "allergies": [],

    "family_history": [],

    "lifestyle": {
        "smoking": None,
        "alcohol": None,
        "occupation": ""
    },

    "ocr_information": {
        "documents_processed": [],
        "extracted_text": ""
    },

    "complaint_specific_details": {},

    "missing_information": [],

    "additional_information": "",

    "conversation_summary": "",

    "safety_flags": []
}


# Ask the AI what should be asked next
next_question = engine.get_next_question(clinical_data)


print("\n===== NEXT QUESTION =====")
print(next_question)