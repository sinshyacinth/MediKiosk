from ai.clinical_ai import MediKioskClinicalAI


def main():

    print("=" * 60)
    print("MEDIKIOSK FULL AI PIPELINE TEST")
    print("=" * 60)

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

    result = ai.process_answer(
        patient_response,
        language
    )


    # ------------------------------------------------
    # ADAPTIVE QUESTIONING LOOP
    # ------------------------------------------------

    while result["status"] == "continue":

        print("\n" + "=" * 60)
        print("CURRENT CLINICAL DATA")
        print("=" * 60)

        print(result["clinical_data"])


        print("\n" + "=" * 60)
        print("NEXT QUESTION")
        print("=" * 60)

        print(result["next_question"])


        # Get patient's answer

        answer = input(
            "\nPatient's answer: "
        )


        # Send answer back to AI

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

    print(result["clinical_data"])


    # ------------------------------------------------
    # SAFETY + SUMMARY
    # ------------------------------------------------

    print("\nGenerating safety assessment and summary...\n")

    final_result = ai.complete_interview()


    print("=" * 60)
    print("SAFETY")
    print("=" * 60)

    print(final_result["safety"])


    print("\n" + "=" * 60)
    print("CLINICAL SUMMARY")
    print("=" * 60)

    print(final_result["summary"])


if __name__ == "__main__":
    main()