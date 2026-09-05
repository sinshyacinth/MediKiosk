try:
    from google import genai
except ImportError:
    genai = None
from dotenv import load_dotenv

import os
import json


load_dotenv()


# --------------------------------------------------
# LOAD CLINICAL JSON SCHEMA
# --------------------------------------------------

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

SCHEMA_PATH = os.path.join(
    BASE_DIR,
    "schemas",
    "clinical_history.json"
)


with open(
    SCHEMA_PATH,
    "r",
    encoding="utf-8"
) as f:

    schema = json.load(f)


# --------------------------------------------------
# ORDER DATA LIKE SCHEMA
# --------------------------------------------------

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

                order_like_schema(
                    item,
                    schema[0]
                )

                if isinstance(item, dict)
                else item

                for item in data
            ]

        return data


    return data


# --------------------------------------------------
# EXTRACTOR
# --------------------------------------------------

class MediKioskAI:

    def __init__(self):

        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) if genai and os.getenv("GEMINI_API_KEY") else None


    def extract(
        self,
        patient_response,
        language,
        existing_data=None
    ):

        prompt = f"""

You are the clinical information extraction
component of MediKiosk.

MediKiosk is an AI-powered clinical
history-taking system.

The patient is communicating in:
{language}

Your job is to extract ONLY information
explicitly provided by the patient.


IMPORTANT RULES:

- Do NOT diagnose the patient.
- Do NOT suggest treatments.
- Do NOT suggest medications.
- Do NOT invent information.
- Do NOT assume information.
- If information is unknown, use null,
  an empty string, or an empty list.
- Translate extracted information into English.
- Preserve medically relevant details accurately.
- Follow the provided clinical JSON structure.
- Return ONLY valid JSON.

- Do NOT extract or infer age or gender for the clinical interview.
- Age and gender are managed separately by the patient profile/database.
- Do NOT calculate BMI.
- Extract height in centimeters when available.
- Extract weight in kilograms when available.
- For temperature, extract the numeric value into temperature_value.
- Extract the reported temperature unit into temperature_unit.
- Supported temperature units are Fahrenheit (F) and Celsius (C).
- Do NOT convert temperature to Celsius yourself.
- Do NOT calculate temperature_c yourself.
- If the temperature unit is not explicitly stated, keep temperature_value and temperature_unit as null rather than assuming a unit.

The existing clinical information is provided
only as context.

EXISTING CLINICAL INFORMATION:

{json.dumps(
    existing_data or {},
    indent=4,
    ensure_ascii=False
)}

PATIENT'S NEW RESPONSE:

{patient_response}

"""

        if self.client is None:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        response = self.client.interactions.create(

            model="gemini-3.5-flash-lite",

            input=prompt,

            response_format={

                "type": "text",

                "mime_type": "application/json",

                "schema": schema
            }
        )


        # Convert JSON text → Python dictionary

        result = json.loads(
            response.output_text
        )


        # Arrange according to schema

        ordered_result = order_like_schema(
            result,
            schema
        )


        # Return formatted JSON

        return json.dumps(
            ordered_result,
            indent=4,
            ensure_ascii=False
        )