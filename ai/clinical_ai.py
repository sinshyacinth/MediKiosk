import json

from ai.extractor import MediKioskAI
from ai.question_engine import QuestionEngine
from ai.safety import SafetyEngine
from ai.summary import ClinicalSummaryGenerator
from ai.clinical_data import merge_clinical_data


class MediKioskClinicalAI:

    def __init__(self):

        # ------------------------------------------
        # AI COMPONENTS
        # ------------------------------------------

        self.extractor = MediKioskAI()

        self.question_engine = QuestionEngine()

        self.safety_engine = SafetyEngine()

        self.summary_generator = ClinicalSummaryGenerator()


        # ------------------------------------------
        # SESSION DATA
        # ------------------------------------------

        self.clinical_data = {}

        self.questions_asked = []

        self.collected_topics = []


    # ==================================================
    # PROCESS PATIENT ANSWER
    # ==================================================

    def process_answer(
        self,
        patient_response,
        language
    ):

        # ------------------------------------------
        # 1. EXTRACT NEW INFORMATION
        # ------------------------------------------

        extracted_json = self.extractor.extract(

            patient_response,

            language,

            self.clinical_data
        )


        extracted_data = json.loads(
            extracted_json
        )


        # ------------------------------------------
        # 2. MERGE NEW INFORMATION
        # ------------------------------------------

        self.clinical_data = merge_clinical_data(

            self.clinical_data,

            extracted_data
        )


        # ------------------------------------------
        # 3. GENERATE NEXT QUESTION
        # ------------------------------------------

        question_json = self.question_engine.get_next_question(

            self.clinical_data,

            self.questions_asked,

            self.collected_topics
        )


        question_data = json.loads(
            question_json
        )


        # ------------------------------------------
        # 4. STORE QUESTION + TOPIC
        # ------------------------------------------

        if question_data.get("status") == "continue":

            question = question_data.get(
                "question"
            )

            topic = question_data.get(
                "information_needed"
            )


            if question:

                self.questions_asked.append(
                    question
                )


            if topic:

                self.collected_topics.append(
                    topic
                )


        # ------------------------------------------
        # 5. RETURN CURRENT STATE
        # ------------------------------------------

        return {

            "status": question_data.get(
                "status"
            ),

            "clinical_data": self.clinical_data,

            "next_question": question_data.get(
                "question"
            ),

            "information_needed": question_data.get(
                "information_needed"
            )
        }


    # ==================================================
    # COMPLETE INTERVIEW
    # ==================================================

    def complete_interview(self):

        # ------------------------------------------
        # 1. RED FLAG DETECTION
        # ------------------------------------------

        safety_json = self.safety_engine.check_red_flags(

            self.clinical_data
        )


        safety_data = json.loads(
            safety_json
        )


        # ------------------------------------------
        # 2. GENERATE SUMMARY
        # ------------------------------------------

        summary_json = self.summary_generator.generate_summary(

            self.clinical_data,

            safety_data.get(
                "red_flags",
                []
            )
        )


        summary_data = json.loads(
            summary_json
        )


        # ------------------------------------------
        # 3. FINAL RESULT
        # ------------------------------------------

        return {

            "clinical_data": self.clinical_data,

            "safety": safety_data,

            "summary": summary_data
        }