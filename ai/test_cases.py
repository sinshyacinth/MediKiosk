from google import genai
from dotenv import load_dotenv
import os
import json

with open("schemas/clinical_history.json", "r", encoding="utf-8") as f:
    schema = json.load(f)


# Load variables from .env
load_dotenv()


def order_like_schema(data, schema):

    if isinstance(schema, dict) and isinstance(data, dict):

        ordered = {}

        for key in schema:
            if key in data:
                ordered[key] = order_like_schema(
                    data[key],
                    schema[key]
                )

        # Keep unexpected keys at the end
        for key in data:
            if key not in ordered:
                ordered[key] = data[key]

        return ordered

    elif isinstance(schema, list) and isinstance(data, list):

        if len(schema) > 0:
            return [
                order_like_schema(item, schema[0])
                if isinstance(item, dict)
                else item
                for item in data
            ]

        return data

    return data


class MediKioskAI:

    def __init__(self):

        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

    def extract(self, patient_response, language):

        prompt = f"""
        You are the AI assistant for MediKiosk,
        an AI-powered clinical history-taking system.

        The patient is communicating in {language}.

        Understand the patient's response and extract
        ONLY the clinical information explicitly provided.

        IMPORTANT RULES:
        - Do NOT diagnose the patient.
        - Do NOT suggest treatments.
        - Do NOT suggest medications.
        - Do NOT invent information.
        - Do NOT assume information that the patient did not provide.
        - If information is unknown, return null or an empty list.
        - Translate extracted information into English.
        - Keep medical information accurate.
        - The output must follow the provided JSON structure.

        PATIENT RESPONSE:
        {patient_response}
        """

        response = self.client.interactions.create(

            model="gemini-3.5-flash",

            input=prompt,

            response_format={
                "type": "text",
                "mime_type": "application/json",

                "schema": {
                    "type": "object",

                    "properties": {

                        "patient": {
                            "type": "object",
                            "properties": {
                                "height_cm": {"type": ["number", "null"]},
                                "weight_kg": {"type": ["number", "null"]},
                            }
                        },

                        "session": {
                            "type": "object",
                            "properties": {
                                "language": {"type": "string"},
                                "input_sources": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                }
                            }
                        },

                        "chief_complaint": {
                            "type": "object",
                            "properties": {
                                "description": {"type": "string"},
                                "duration": {"type": "string"},
                                "severity": {"type": ["number", "null"]}
                            }
                        },

                        "symptoms": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "duration": {"type": "string"},
                                    "severity": {"type": ["number", "null"]},
                                    "status": {"type": "string"}
                                }
                            }
                        },

                        "medical_history": {
                            "type": "object",
                            "properties": {
                                "conditions": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                },
                                "previous_surgeries": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                },
                                "previous_hospitalizations": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                }
                            }
                        },

                        "medications": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "name": {"type": "string"},
                                    "dosage": {"type": "string"},
                                    "frequency": {"type": "string"},
                                    "source": {"type": "string"}
                                }
                            }
                        },

                        "allergies": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "properties": {
                                    "substance": {"type": "string"},
                                    "reaction": {"type": "string"},
                                    "source": {"type": "string"}
                                }
                            }
                        },

                        "family_history": {
                            "type": "array",
                            "items": {"type": "string"}
                        },

                        "lifestyle": {
                            "type": "object",
                            "properties": {
                                "smoking": {"type": ["boolean", "null"]},
                                "alcohol": {"type": ["boolean", "null"]},
                                "occupation": {"type": "string"}
                            }
                        },

                        "ocr_information": {
                            "type": "object",
                            "properties": {
                                "documents_processed": {
                                    "type": "array",
                                    "items": {"type": "string"}
                                },
                                "extracted_text": {"type": "string"}
                            }
                        },

                        "complaint_specific_details": {
                            "type": "object"
                        },

                        "missing_information": {
                            "type": "array",
                            "items": {"type": "string"}
                        },

                        "additional_information": {
                            "type": "string"
                        },

                        "conversation_summary": {
                            "type": "string"
                        },

                        "safety_flags": {
                            "type": "array",
                            "items": {"type": "string"}
                        }
                    }
                }
            }
        )

        result = json.loads(response.output_text)

        ordered_result = order_like_schema(result, schema)

        return json.dumps(
        ordered_result,
        indent=4,
        ensure_ascii=False
)


class MedicalCaseTest(MediKioskAI):

    def test_case(self, patient_response, language):

        return self.extract(
            patient_response,
            language
        )

# ==============================
# MEDICAL CASE TESTS
# ==============================

case = MedicalCaseTest()


# ==============================
# CASE 1: ABDOMINAL PAIN
# ==============================

print("\n===== ABDOMINAL PAIN CASE =====")

result = case.test_case(
    """
    I have been having pain in the lower right side of my abdomen
    since yesterday. The pain is quite severe.
    I also feel nauseous and I vomited twice.
    """,
    "English"
)

print(result)


# ==============================
# CASE 2: HEADACHE
# ==============================

print("\n===== HEADACHE CASE =====")

result = case.test_case(
    """
    Mujhe kal se bahut tez headache ho raha hai.
    Dard forehead mein hai aur bright light mein aur badh jaata hai.
    Mujhe thoda nausea bhi ho raha hai.
    """,
    "Hinglish"
)

print(result)


# ==============================
# CASE 3: CHEST PAIN
# ==============================

print("\n===== CHEST PAIN CASE =====")

result = case.test_case(
    """
    I have been having chest pain for about 30 minutes.
    It feels like pressure in the center of my chest.
    I am also sweating and feeling short of breath.
    """,
    "English"
)

print(result)


# ==============================
# CASE 4: DIABETES FOLLOW-UP
# ==============================

print("\n===== DIABETES FOLLOW-UP CASE =====")

result = case.test_case(
    """
    I have diabetes for the past 6 years.
    I take metformin 500 mg twice a day.
    For the last two weeks, I have been feeling unusually thirsty
    and I am urinating more frequently than usual.
    """,
    "English"
)

print(result)


# ==============================
# CASE 5: SKIN COMPLAINT
# ==============================

print("\n===== SKIN COMPLAINT CASE =====")

result = case.test_case(
    """
    Mere haath par pichle ek hafte se red rash hai.
    It is itchy and has become worse over the last two days.
    I have not used any new medicine recently.
    """,
    "Hinglish"
)

print(result)