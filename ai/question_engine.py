from google import genai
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
# QUESTION ENGINE
# --------------------------------------------------

class QuestionEngine:

    def __init__(self):

        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

    # --------------------------------------------------
    # GET RELEVANT TOPICS
    # --------------------------------------------------

    def get_relevant_topics(self, clinical_data):

        # Safety check
        if not isinstance(clinical_data, dict):
            return []

        chief_complaint = clinical_data.get(
            "chief_complaint",
            {}
        )

        # --------------------------------------------------
        # Handle dictionary format
        # --------------------------------------------------

        if isinstance(chief_complaint, dict):

            category = chief_complaint.get(
                "category",
                ""
            )

            description = chief_complaint.get(
                "description",
                ""
            )

        # --------------------------------------------------
        # Handle old string format
        # --------------------------------------------------

        elif isinstance(chief_complaint, str):

            category = ""
            description = chief_complaint

        else:

            category = ""
            description = ""

        # Make sure values are strings
        if not isinstance(category, str):
            category = ""

        if not isinstance(description, str):
            description = ""

        # --------------------------------------------------
        # Try standardized category first
        # --------------------------------------------------

        category = category.lower().strip()

        if category:

            if category in QUESTION_GUIDELINES:

                return QUESTION_GUIDELINES[
                    category
                ].get("topics", [])

        # --------------------------------------------------
        # Fallback using complaint description
        # --------------------------------------------------

        complaint_text = description.lower().strip()

        if complaint_text:

            for condition, data in QUESTION_GUIDELINES.items():

                condition_name = condition.replace(
                    "_",
                    " "
                ).lower()

                # IMPORTANT:
                # This check must be INSIDE the loop.
                if condition_name in complaint_text:

                    return data.get("topics", [])

        # --------------------------------------------------
        # No matching complaint found
        # --------------------------------------------------

        return []

    # --------------------------------------------------
    # GET NEXT QUESTION
    # --------------------------------------------------

    def get_next_question(
        self,
        clinical_data,
        questions_asked,
        collected_topics
    ):

        # Safety defaults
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

5. The question must be relevant to the patient's
   current complaint.

6. Prefer the most clinically useful missing
   information rather than asking every possible
   question.

7. Only select topics from the provided relevant
   clinical topics whenever possible.

8. Do not ask unnecessary demographic questions if
   the information already exists.

9. If enough relevant information has been collected,
   return status = "done".

10. Ask questions in a natural way that a patient
    can easily understand.

11. If the patient is communicating in another
    language, generate the question in that language.

12. Do not combine multiple questions into one question.

13. Do not ask about unrelated medical conditions
    unless they are relevant to the current complaint
    or already identified as part of the patient's
    medical history.

14. NEVER select an information_needed topic that
    already appears in TOPICS ALREADY COLLECTED.

15. If a topic has already been asked and the patient
    has provided an answer, consider that topic
    collected and move to another missing topic.

16. If there are no clinically relevant missing topics,
    return status = "done".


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
    "information_needed": "specific topic being collected"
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
        # PARSE AND VALIDATE RESPONSE
        # --------------------------------------------------

        try:

            result = json.loads(
                response.output_text
            )

        except (json.JSONDecodeError, TypeError):

            # Fail safely instead of crashing the interview
            return json.dumps({
                "status": "done",
                "question": None,
                "information_needed": None
            })

        # --------------------------------------------------
        # VALIDATE STATUS
        # --------------------------------------------------

        status = result.get("status")

        if status not in ["continue", "done"]:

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

        question = result.get("question")
        information_needed = result.get(
            "information_needed"
        )

        # --------------------------------------------------
        # SAFETY CHECK AGAINST DUPLICATE TOPICS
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
