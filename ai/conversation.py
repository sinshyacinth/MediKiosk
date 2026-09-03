from extractor import MediKioskAI
from question_engine import QuestionEngine
import json


def merge_clinical_data(existing, new_data):

    if not isinstance(existing, dict):
        existing = {}

    if not isinstance(new_data, dict):
        return existing

    for key, value in new_data.items():

        # 1. Dictionary → recursively merge
        if isinstance(value, dict):

            if key not in existing:
                existing[key] = {}

            existing[key] = merge_clinical_data(
                existing[key],
                value
            )

        # 2. List → add new items
        elif isinstance(value, list):

            if key not in existing:
                existing[key] = []

            for item in value:

                if item not in existing[key]:
                    existing[key].append(item)

        # 3. Normal values → update only with useful data
        else:

            if value is not None and value != "":
                existing[key] = value

    return existing


class MediKioskConversation:

    def __init__(self, language):

        self.language = language

        self.extractor = MediKioskAI()
        self.question_engine = QuestionEngine()

        self.clinical_data = {}
        self.questions_asked = []
        self.collected_topics = []


    def process_response(self, patient_response):

    # 1. Extract information from patient's answer
        extracted = self.extractor.extract(
        patient_response,
        self.language,
        self.clinical_data
    )

    # 2. Convert JSON string into dictionary
        extracted_data = json.loads(extracted)

    # 3. Merge new information with existing information
        self.clinical_data = merge_clinical_data(
        self.clinical_data,
        extracted_data
    )

    # 4. Ask question engine for next question
        result = self.question_engine.get_next_question(
        self.clinical_data,
        self.questions_asked,
        self.collected_topics
    )
        
        result_data = json.loads(result)

    # 5. If interview isn't finished,
    #    remember this question
        if result_data["status"] == "continue":

            question = result_data["question"]

            topic = result_data["information_needed"]

            self.questions_asked.append(result_data["question"])

            self.collected_topics.append(result_data["information_needed"])

            return question

    # Finish interview
        return "DONE"