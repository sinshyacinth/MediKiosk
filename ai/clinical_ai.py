import json

from ai.extractor import MediKioskAI
from ai.question_engine import QuestionEngine
from ai.safety import SafetyEngine
from ai.summary import ClinicalSummaryGenerator
from ai.clinical_data import merge_clinical_data
from ai.clinical_utils import calculate_bmi, normalize_temperature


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
    # UPDATE DERIVED VITALS
    # ==================================================

    def update_derived_vitals(self):
        """
        Calculate derived vital information from
        extracted height, weight, and temperature data.

        BMI and temperature conversion are handled
        deterministically in Python, not by the LLM.
        """

        vitals = self.clinical_data.get(
            "vitals",
            {}
        )

        # ------------------------------------------
        # 1. CALCULATE BMI
        # ------------------------------------------

        height_cm = vitals.get(
            "height_cm"
        )

        weight_kg = vitals.get(
            "weight_kg"
        )

        if (
            height_cm is not None
            and weight_kg is not None
        ):

            bmi = calculate_bmi(
                height_cm,
                weight_kg
            )

            if bmi is not None:
                self.clinical_data["vitals"]["bmi"] = bmi

        # ------------------------------------------
        # 2. NORMALIZE TEMPERATURE
        # ------------------------------------------

        temperature_value = vitals.get(
            "temperature_value"
        )

        temperature_unit = vitals.get(
            "temperature_unit"
        )

        if (
            temperature_value is not None
            and temperature_unit is not None
        ):

            temperature_c = normalize_temperature(
                temperature_value,
                temperature_unit
            )

            if temperature_c is not None:
                self.clinical_data[
                    "vitals"
                ]["temperature_c"] = temperature_c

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
        # 3. CALCULATE DERIVED VITALS
        # ------------------------------------------

        self.update_derived_vitals()

        # ------------------------------------------
        # 4. GENERATE NEXT QUESTION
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
        # 5. STORE QUESTION + TOPIC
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
        # 6. RETURN CURRENT STATE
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
        # 1. UPDATE DERIVED VITALS
        # ------------------------------------------

        self.update_derived_vitals()

        # ------------------------------------------
        # 2. RED FLAG DETECTION
        # ------------------------------------------

        safety_json = self.safety_engine.check_red_flags(
            self.clinical_data
        )

        safety_data = json.loads(
            safety_json
        )

        # ------------------------------------------
        # 3. GENERATE SUMMARY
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
        # 4. FINAL RESULT
        # ------------------------------------------

        return {
            "clinical_data": self.clinical_data,
            "safety": safety_data,
            "summary": summary_data
        }