import json

from safety import SafetyEngine


safety = SafetyEngine()


clinical_data = {

    "patient": {
        "age": 45,
        "gender": "male"
    },

    "chief_complaint": {
        "description": "Chest pain",
        "duration": "30 minutes",
        "severity": 9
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
    ]
}


result = safety.check_red_flags(
    clinical_data
)


print("\n==============================")
print("       SAFETY ENGINE")
print("==============================")

print(
    json.dumps(
        json.loads(result),
        indent=4,
        ensure_ascii=False
    )
)