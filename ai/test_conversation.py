from conversation import MediKioskConversation


conversation = MediKioskConversation("Hinglish")


print("===================================")
print("        MEDIKIOSK AI TEST")
print("===================================")

print("\nMediKiosk:")
print("Aapko kya problem ho rahi hai?")


while True:

    patient_response = input("\nPatient: ")

    result = conversation.process_response(
        patient_response
    )

    print("\nMediKiosk:")
    print(result)

    print("\nCurrent Clinical Data:")
    print(conversation.clinical_data)

    if "DONE" in result.upper():

        print("\n===== INTERVIEW COMPLETE =====")

        break