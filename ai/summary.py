import os
import json

try:
    from google import genai
except ImportError:
    genai = None
from dotenv import load_dotenv


load_dotenv()


class ClinicalSummaryGenerator:

    def __init__(self):

        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) if genai and os.getenv("GEMINI_API_KEY") else None


    def generate_summary(
        self,
        clinical_data,
        safety_flags=None
    ):

        if safety_flags is None:
            safety_flags = []


        prompt = f"""

You are the clinical summary generation
component of MediKiosk.

Your job is to convert the collected patient
history into a concise structured summary
for a doctor.

You are NOT diagnosing the patient.

You must NOT:

- create a diagnosis
- recommend treatment
- prescribe medication
- invent information
- assume information

Only summarize information present in the
clinical data.

CLINICAL DATA:

{json.dumps(
    clinical_data,
    indent=4,
    ensure_ascii=False
)}

SAFETY FLAGS:

{json.dumps(
    safety_flags,
    indent=4,
    ensure_ascii=False
)}

Return ONLY valid JSON.

Use this structure:

{{
    "patient": {{
        "age": null,
        "gender": "",
        "height_cm": null,
        "weight_kg": null
    }},

    "chief_complaint": {{}},

    "symptoms": [],

    "medical_history": {{
        "conditions": [],
        "previous_surgeries": [],
        "previous_hospitalizations": []
    }},

    "medications": [],

    "allergies": [],

    "family_history": [],

    "lifestyle": {{}},

    "ocr_information": {{}},

    "complaint_specific_details": {{}},

    "additional_information": "",

    "missing_information": [],

    "safety_flags": [],

    "conversation_summary": ""
}}

The conversation_summary must be concise
and doctor-facing.

Do not add information that was not provided.

"""


        if self.client is None:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        response = self.client.interactions.create(

            model="gemini-3.5-flash-lite",

            input=prompt,

            response_format={

                "type": "text",

                "mime_type": "application/json",

                "schema": {

                    "type": "object",

                    "properties": {

                        "patient": {
                            "type": "object"
                        },

                        "chief_complaint": {
                            "type": "object"
                        },

                        "symptoms": {
                            "type": "array"
                        },

                        "medical_history": {
                            "type": "object"
                        },

                        "medications": {
                            "type": "array"
                        },

                        "allergies": {
                            "type": "array"
                        },

                        "family_history": {
                            "type": "array"
                        },

                        "lifestyle": {
                            "type": "object"
                        },

                        "ocr_information": {
                            "type": "object"
                        },

                        "complaint_specific_details": {
                            "type": "object"
                        },

                        "additional_information": {
                            "type": "string"
                        },

                        "missing_information": {
                            "type": "array"
                        },

                        "safety_flags": {
                            "type": "array"
                        },

                        "conversation_summary": {
                            "type": "string"
                        }
                    },

                    "required": [
                        "patient",
                        "chief_complaint",
                        "symptoms",
                        "medical_history",
                        "medications",
                        "allergies",
                        "family_history",
                        "lifestyle",
                        "ocr_information",
                        "complaint_specific_details",
                        "additional_information",
                        "missing_information",
                        "safety_flags",
                        "conversation_summary"
                    ]
                }
            }
        )


        return response.output_text