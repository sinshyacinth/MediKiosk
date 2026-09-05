from uuid import UUID

from database.models import ConsentRecord, HistorySession, Patient


def patient(db, user_id):
    try:
        uid = UUID(str(user_id))
    except (ValueError, TypeError):
        return None

    return db.query(Patient).filter(
        Patient.user_id == uid
    ).first()


def owned_session(db, patient_id, session_id):
    if session_id is None:
        return None

    try:
        sid = UUID(str(session_id))
    except (ValueError, TypeError):
        return None

    return (
        db.query(HistorySession)
        .filter(
            HistorySession.id == sid,
            HistorySession.patient_id == patient_id,
        )
        .first()
    )


def create_consent(db, user_id, data):
    p = patient(db, user_id)

    if not p:
        raise ValueError("PATIENT_NOT_FOUND")

    if data.history_session_id is not None:
        if not owned_session(db, p.id, data.history_session_id):
            raise ValueError("HISTORY_SESSION_NOT_FOUND")

    if not data.consent_given and any(
        (
            data.voice_consent,
            data.document_consent,
            data.ai_processing_consent,
            data.hospital_sharing_consent,
            data.abdm_sharing_consent,
        )
    ):
        raise ValueError("CONSENT_REQUIRED")

    c = ConsentRecord(
        patient_id=p.id,
        **data.model_dump(),
    )

    db.add(c)
    db.commit()
    db.refresh(c)

    return c


def latest_for_session(db, user_id, session_id):
    p = patient(db, user_id)

    if not p:
        return None

    s = owned_session(db, p.id, session_id)

    if not s:
        return None

    return (
        db.query(ConsentRecord)
        .filter(
            ConsentRecord.history_session_id == s.id
        )
        .order_by(
            ConsentRecord.consent_timestamp.desc()
        )
        .first()
    )


def latest_for_patient_session(db, patient_id, session_id):
    try:
        pid = UUID(str(patient_id))
        sid = UUID(str(session_id))
    except (ValueError, TypeError):
        return None

    session = (
        db.query(HistorySession)
        .filter(
            HistorySession.id == sid,
            HistorySession.patient_id == pid,
        )
        .first()
    )

    if not session:
        return None

    return (
        db.query(ConsentRecord)
        .filter(
            ConsentRecord.history_session_id == session.id,
            ConsentRecord.patient_id == pid,
        )
        .order_by(
            ConsentRecord.consent_timestamp.desc()
        )
        .first()
    )


def has_consent(db, user_id, session_id, field=None):
    record = latest_for_session(
        db,
        user_id,
        session_id,
    )

    if not record or not record.consent_given:
        return False

    if field is None:
        return True

    return bool(getattr(record, field, False))


def has_patient_session_consent(
    db,
    patient_id,
    session_id,
    field=None,
):
    record = latest_for_patient_session(
        db,
        patient_id,
        session_id,
    )

    if not record or not record.consent_given:
        return False

    if field is None:
        return True

    return bool(getattr(record, field, False))
