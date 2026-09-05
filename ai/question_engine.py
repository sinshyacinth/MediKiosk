try:
    from google import genai
except ImportError:
    genai = None

from dotenv import load_dotenv

import os
import json

from pathlib import Path


# --------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

load_dotenv()


# --------------------------------------------------
# LOAD QUESTION GUIDELINES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[1]

with open(
    BASE_DIR / "schemas" / "question_guidelines.json",
    "r",
    encoding="utf-8"
) as f:
    QUESTION_GUIDELINES = json.load(f)


# --------------------------------------------------
# GENERAL REQUIRED INTERVIEW TOPICS
# --------------------------------------------------

GENERAL_TOPICS = [
    "height",
    "weight"
]


# --------------------------------------------------
# QUESTION ENGINE
# --------------------------------------------------

class QuestionEngine:

    def __init__(self):

        self.client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) if genai and os.getenv("GEMINI_API_KEY") else None

    # --------------------------------------------------
    # GET RELEVANT TOPICS
    # --------------------------------------------------

    def get_relevant_topics(self, clinical_data):

        if not isinstance(clinical_data, dict):
            return GENERAL_TOPICS.copy()

        relevant_topics = []

        # --------------------------------------------------
        # GET CHIEF COMPLAINT
        # --------------------------------------------------

        chief_complaint = clinical_data.get(
            "chief_complaint",
            {}
        )

        if isinstance(chief_complaint, dict):

            description = chief_complaint.get(
                "description",
                ""
            )

        elif isinstance(chief_complaint, str):

            description = chief_complaint

        else:

            description = ""

        if not isinstance(description, str):
            description = ""

        complaint_text = description.lower().strip()

        # --------------------------------------------------
        # MATCH COMPLAINT TO QUESTION GUIDELINES
        # --------------------------------------------------

        if complaint_text:

            for condition, data in QUESTION_GUIDELINES.items():

                condition_name = condition.replace(
                    "_",
                    " "
                ).lower()

                if condition_name in complaint_text:

                    topics = data.get(
                        "topics",
                        []
                    )

                    if isinstance(topics, list):
                        relevant_topics.extend(topics)

                    break

        # --------------------------------------------------
        # ALWAYS INCLUDE HEIGHT + WEIGHT
        # --------------------------------------------------

        for topic in GENERAL_TOPICS:

            if topic not in relevant_topics:
                relevant_topics.append(topic)

        # --------------------------------------------------
        # REMOVE DUPLICATES
        # --------------------------------------------------

        return list(dict.fromkeys(relevant_topics))

    # --------------------------------------------------
    # CHECK WHETHER TOPIC IS ALREADY COLLECTED
    # --------------------------------------------------

    def is_topic_collected(
        self,
        topic,
        clinical_data
    ):

        if not isinstance(clinical_data, dict):
            return False

        vitals = clinical_data.get(
            "vitals",
            {}
        )

        if not isinstance(vitals, dict):
            vitals = {}

        # --------------------------------------------------
        # HEIGHT
        # --------------------------------------------------

        if topic == "height":

            return vitals.get(
                "height_cm"
            ) is not None

        # --------------------------------------------------
        # WEIGHT
        # --------------------------------------------------

        if topic == "weight":

            return vitals.get(
                "weight_kg"
            ) is not None

        # --------------------------------------------------
        # TEMPERATURE
        # --------------------------------------------------

        if topic == "temperature":

            return (
                vitals.get("temperature_value") is not None
                or vitals.get("temperature_c") is not None
            )

        # --------------------------------------------------
        # CHIEF COMPLAINT
        # --------------------------------------------------

        chief_complaint = clinical_data.get(
            "chief_complaint",
            {}
        )

        if isinstance(chief_complaint, dict):

            if topic == "duration":
                return bool(
                    chief_complaint.get("duration")
                )

            if topic == "severity":
                return (
                    chief_complaint.get("severity")
                    is not None
                )

        # --------------------------------------------------
        # GENERAL SYMPTOM TOPICS
        # --------------------------------------------------

        symptoms = clinical_data.get(
            "symptoms",
            []
        )

        if not isinstance(symptoms, list):
            symptoms = []

        for symptom in symptoms:

            if not isinstance(symptom, dict):
                continue

            details = symptom.get(
                "details",
                {}
            )

            if not isinstance(details, dict):
                details = {}

            # Topic directly represented by symptom
            if topic.lower() == symptom.get(
                "name",
                ""
            ).lower():

                return True

            # Topic represented inside details
            if topic in details:

                value = details.get(topic)

                if value is not None and value != "":
                    return True

        # --------------------------------------------------
        # OTHER CLINICAL DATA
        # --------------------------------------------------

        if topic in clinical_data:

            value = clinical_data.get(topic)

            if value is not None and value != "":
                return True

        return False

    # --------------------------------------------------
    # GET NEXT QUESTION
    # --------------------------------------------------

    def get_next_question(
        self,
        clinical_data,
        questions_asked=None,
        collected_topics=None
    ):

        # --------------------------------------------------
        # SAFETY DEFAULTS
        # --------------------------------------------------

        if not isinstance(clinical_data, dict):
            clinical_data = {}

        if not isinstance(questions_asked, list):
            questions_asked = []

        if not isinstance(collected_topics, list):
            collected_topics = []

        # --------------------------------------------------
        # GET RELEVANT TOPICS
        # --------------------------------------------------

        relevant_topics = self.get_relevant_topics(
            clinical_data
        )

        # --------------------------------------------------
        # REMOVE TOPICS ALREADY PRESENT IN DATA
        # --------------------------------------------------

        missing_topics = []

        for topic in relevant_topics:

            if topic in collected_topics:
                continue

            if self.is_topic_collected(
                topic,
                clinical_data
            ):
                continue

            missing_topics.append(topic)

        # --------------------------------------------------
        # IF NOTHING IS MISSING
        # --------------------------------------------------

        if not missing_topics:

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # PROMPT
        # --------------------------------------------------

        prompt = f"""
You are the adaptive clinical history-taking engine
for MediKiosk.

MediKiosk is an AI-powered clinical history-taking
system used before a doctor consultation.

Your job is ONLY to decide what SINGLE piece of
clinically relevant information should be collected next.

You are NOT a doctor.

You must NOT:

- diagnose the patient
- recommend treatment
- prescribe medication
- suggest a diagnosis
- invent patient information
- assume information that the patient has not provided

IMPORTANT RULES:

1. Ask ONLY ONE question at a time.

2. NEVER repeat a question that has already been asked.

3. DO NOT ask for information that is already present
   in the clinical data.

4. DO NOT ask about a topic that has already been
   collected.

5. Only select the information_needed topic from
   MISSING TOPICS.

6. Prefer the most clinically useful missing
   information.

7. Height and weight are required interview information
   and must be collected if they are missing.

8. Age and gender must NOT be asked.
   They are managed separately through the patient
   profile/database.

9. BMI must NOT be asked from the patient.
   BMI is calculated automatically from height and weight.

10. If temperature is needed, ask for the patient's
    temperature and, when possible, the unit
    (Celsius or Fahrenheit).

11. Do NOT ask unnecessary demographic questions.

12. If enough relevant information has been collected,
    return status = "done".

13. Ask questions in a natural way that a patient
    can easily understand.

14. If the patient is communicating in another language,
    generate the question in that language.

15. Do not combine multiple questions into one question.

16. Do not ask about unrelated medical conditions unless
    relevant to the current complaint or already present
    in the medical history.

17. NEVER select an information_needed topic that is
    not present in MISSING TOPICS.

18. If there are no missing topics, return status = "done".

CURRENT CLINICAL INFORMATION:

{json.dumps(
    clinical_data,
    indent=4,
    ensure_ascii=False
)}

QUESTIONS ALREADY ASKED:

{json.dumps(
    questions_asked,
    indent=4,
    ensure_ascii=False
)}

TOPICS ALREADY COLLECTED:

{json.dumps(
    collected_topics,
    indent=4,
    ensure_ascii=False
)}

MISSING TOPICS:

{json.dumps(
    missing_topics,
    indent=4,
    ensure_ascii=False
)}

RELEVANT CLINICAL TOPICS:

{json.dumps(
    relevant_topics,
    indent=4,
    ensure_ascii=False
)}

Return ONLY valid JSON.

If another question is needed:

{{
    "status": "continue",
    "question": "ONE question to ask the patient",
    "information_needed": "ONE topic from MISSING TOPICS"
}}

If enough relevant information has been collected:

{{
    "status": "done",
    "question": null,
    "information_needed": null
}}
"""

        # --------------------------------------------------
        # GEMINI STRUCTURED OUTPUT
        # --------------------------------------------------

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

                        "status": {
                            "type": "string",
                            "enum": [
                                "continue",
                                "done"
                            ]
                        },

                        "question": {
                            "type": [
                                "string",
                                "null"
                            ]
                        },

                        "information_needed": {
                            "type": [
                                "string",
                                "null"
                            ]
                        }
                    },

                    "required": [
                        "status",
                        "question",
                        "information_needed"
                    ]
                }
            }
        )

        # --------------------------------------------------
        # PARSE RESPONSE
        # --------------------------------------------------

        try:

            result = json.loads(
                response.output_text
            )

        except (
            json.JSONDecodeError,
            TypeError
        ):

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # VALIDATE STATUS
        # --------------------------------------------------

        status = result.get(
            "status"
        )

        if status not in [
            "continue",
            "done"
        ]:

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # DONE RESPONSE
        # --------------------------------------------------

        if status == "done":

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # CONTINUE RESPONSE
        # --------------------------------------------------

        question = result.get(
            "question"
        )

        information_needed = result.get(
            "information_needed"
        )

        # --------------------------------------------------
        # VALIDATE QUESTION
        # --------------------------------------------------

        if not question or not isinstance(
            question,
            str
        ):

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # VALIDATE TOPIC
        # --------------------------------------------------

        if information_needed not in missing_topics:

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # FINAL DUPLICATE SAFETY CHECK
        # --------------------------------------------------

        if information_needed in collected_topics:

            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # RETURN FINAL RESULT
        # --------------------------------------------------

        return json.dumps({

            "status": "continue",

            "question": question,

            "information_needed": information_needed

        })