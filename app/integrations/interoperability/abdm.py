from app.integrations.interoperability.fhir import patient_payload


def abdm_patient_payload(patient, clinical_data=None, summary=None):
    payload = patient_payload(patient)
    payload.update(
        {
            "standard": "ABDM-compatible adapter payload",
            "clinicalHistory": clinical_data or {},
            "clinicalSummary": summary,
        }
    )
    return payload
