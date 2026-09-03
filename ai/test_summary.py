import json

from summary import ClinicalSummaryGenerator


summary_generator = ClinicalSummaryGenerator()


clinical_data = {

    "patient": {
        "age": 45,
        "gender": "male"
    },

    "chief_complaint": {
        "description": "Chest pain",
        "duration": "30 minutes",
        "severity": 9,
        "category": "chest_pain"
    },

    "symptoms": [
        {
            "name": "breathing difficulty",
            "duration": "30 minutes",
            "severity": 8,
            "status": "present"
        },
        {
            "name": "sweating",
            "duration": "20 minutes",
            "severity": 7,
            "status": "present"
        }
    ],

    "medical_history": {
        "conditions": [
            "diabetes"
        ],
        "previous_surgeries": [],
        "previous_hospitalizations": []
    },

    "medications": [
        {
            "name": "Metformin",
            "dosage": "500 mg",
            "frequency": "twice daily",
            "source": "patient"
        }
    ],

    "allergies": [
        {
            "substance": "Penicillin",
            "reaction": "rash",
            "source": "patient"
        }
    ]
}


safety_flags = [
    {
        "flag": "Severe chest pain",
        "severity": "high",
        "reason": "Patient reported severe chest pain with breathing difficulty and sweating.",
        "source": "patient"
    }
]


result = summary_generator.generate_summary(
    clinical_data,
    safety_flags
)


print("\n==============================")
print("      CLINICAL SUMMARY")
print("==============================")

print(
    json.dumps(
        json.loads(result),
        indent=4,
        ensure_ascii=False
    )
)