from ai.clinical_ai import MediKioskClinicalAI


def main():

    print("=" * 60)
    print("MEDIKIOSK FULL AI PIPELINE TEST")
    print("=" * 60)

    # Initialize MediKiosk Clinical AI
    ai = MediKioskClinicalAI()

    language = "Hinglish"

    # ------------------------------------------------
    # FIRST PATIENT RESPONSE
    # ------------------------------------------------

    patient_response = """
    Mujhe pichle 3 din se bukhaar aur khaansi hai.
    Main diabetes ka patient hoon aur metformin leta hoon.
    Mujhe penicillin se allergy hai.
    """

    print("\nPATIENT:")
    print(patient_response)

    print("\nProcessing...\n")

    # Process the patient's first response
    result = ai.process_answer(
        patient_response,
        language
    )

    # ------------------------------------------------
    # ADAPTIVE QUESTIONING LOOP
    # ------------------------------------------------

    while result.get("status") == "continue":

        print("\n" + "=" * 60)
        print("CURRENT CLINICAL DATA")
        print("=" * 60)

        print(result.get("clinical_data", {}))

        print("\n" + "=" * 60)
        print("NEXT QUESTION")
        print("=" * 60)

        # next_question may be a structured dictionary
        # returned by QuestionEngine
        next_question = result.get("next_question")

        if isinstance(next_question, dict):
            question_text = next_question.get(
                "question",
                "No question generated."
            )
        else:
            question_text = str(next_question)

        print(question_text)

        # ------------------------------------------------
        # GET PATIENT'S ANSWER
        # ------------------------------------------------

        answer = input("\nPatient's answer: ").strip()

        # Prevent empty responses from being submitted
        if not answer:
            print("\nPlease provide an answer.")
            continue

        # ------------------------------------------------
        # SEND ANSWER BACK TO AI
        # ------------------------------------------------

        result = ai.process_answer(
            answer,
            language
        )

    # ------------------------------------------------
    # INTERVIEW COMPLETE
    # ------------------------------------------------

    print("\n" + "=" * 60)
    print("INTERVIEW COMPLETE")
    print("=" * 60)

    print("\nFinal Clinical Data:")
    print(result.get("clinical_data", {}))

    # ------------------------------------------------
    # SAFETY + SUMMARY
    # ------------------------------------------------

    print("\nGenerating safety assessment and summary...\n")

    final_result = ai.complete_interview()

    # ------------------------------------------------
    # SAFETY ASSESSMENT
    # ------------------------------------------------

    print("=" * 60)
    print("SAFETY")
    print("=" * 60)

    print(final_result.get("safety", "No safety assessment available."))

    # ------------------------------------------------
    # CLINICAL SUMMARY
    # ------------------------------------------------

    print("\n" + "=" * 60)
    print("CLINICAL SUMMARY")
    print("=" * 60)

    print(final_result.get("summary", "No clinical summary available."))


if __name__ == "__main__":
    main()
