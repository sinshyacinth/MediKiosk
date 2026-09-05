import base64
import json
from datetime import datetime, timezone


def _json_attachment(data):
    raw = json.dumps(data or {}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return {
        "contentType": "application/json",
        "data": base64.b64encode(raw).decode("ascii"),
    }


def patient_bundle(patient, clinical_data=None, summary=None):
    resources = [
        {
            "resourceType": "Patient",
            "id": str(patient.id),
            "name": [{"text": patient.name}],
            "gender": patient.gender,
            "birthDate": patient.date_of_birth.isoformat(),
        }
    ]
    if clinical_data is not None:
        resources.append(
            {
                "resourceType": "DocumentReference",
                "id": "clinical-history",
                "status": "current",
                "description": "MediKiosk structured clinical history",
                "content": [{"attachment": _json_attachment(clinical_data)}],
            }
        )
    if summary is not None:
        resources.append(
            {
                "resourceType": "DocumentReference",
                "id": "clinical-summary",
                "status": "current",
                "description": "MediKiosk clinical summary",
                "content": [{"attachment": _json_attachment(summary)}],
            }
        )
    return {
        "resourceType": "Bundle",
        "type": "collection",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "entry": [{"resource": resource} for resource in resources],
    }


def patient_payload(patient):
    return {
        "patientId": str(patient.id),
        "abhaId": patient.abha_id,
        "name": patient.name,
        "gender": patient.gender,
        "dateOfBirth": patient.date_of_birth.isoformat(),
        "source": "MediKiosk",
    }
