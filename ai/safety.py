try:
    from google import genai
except ImportError:
    genai = None
from dotenv import load_dotenv
import os
import json


load_dotenv()


class SafetyEngine:

    def __init__(self):

        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) if genai and os.getenv("GEMINI_API_KEY") else None


    def check_red_flags(self, clinical_data):

        prompt = f"""
You are the safety screening component of MediKiosk,
an AI-powered clinical history-taking system.

Your job is to identify potentially concerning or
urgent information explicitly present in the patient's
clinical history.

You are NOT diagnosing the patient.

You must NOT:
- diagnose a disease
- recommend treatment
- prescribe medication
- invent symptoms
- assume information that the patient did not provide

Only identify potential red flags based on information
explicitly present in the clinical data.

Review the patient's complete clinical information:

{json.dumps(
    clinical_data,
    indent=4,
    ensure_ascii=False
)}

Return ONLY valid JSON in this format:

{{
    "red_flags": [
        {{
            "flag": "description of concerning finding",
            "severity": "high",
            "reason": "why this information may require attention",
            "source": "patient"
        }}
    ]
}}

Severity must be one of:

"high"
"medium"
"low"

If there are no potential red flags, return:

{{
    "red_flags": []
}}

Do not create a red flag merely because information
is missing.

Only use information actually present in the
clinical data.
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
                        "red_flags": {
                            "type": "array",

                            "items": {
                                "type": "object",

                                "properties": {

                                    "flag": {
                                        "type": "string"
                                    },

                                    "severity": {
                                        "type": "string",

                                        "enum": [
                                            "high",
                                            "medium",
                                            "low"
                                        ]
                                    },

                                    "reason": {
                                        "type": "string"
                                    },

                                    "source": {
                                        "type": "string"
                                    }
                                },

                                "required": [
                                    "flag",
                                    "severity",
                                    "reason",
                                    "source"
                                ]
                            }
                        }
                    },

                    "required": [
                        "red_flags"
                    ]
                }
            }
        )

        return response.output_text