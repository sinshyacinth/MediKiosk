import json
import re
from datetime import date, datetime, timezone
from uuid import UUID

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.services.consent_service import has_consent
from database.models import (
    AIExtraction,
    ClinicalHistory,
    ClinicalSummary,
    HistorySession,
    Patient,
    SessionQuestion,
)
from ai.clinical_data import merge_clinical_data
from ai.clinical_utils import calculate_bmi, normalize_temperature

try:
    from ai.clinical_ai import MediKioskClinicalAI
except Exception:
    MediKioskClinicalAI = None


class ClinicalAIService:
    MODEL = "gemini-3.5-flash-lite"
    PROMPT_VERSION = "team-ai-v1"

    def __init__(self):
        self._states: dict[str, object] = {}

    def _state(self, sid, language):
        key = str(sid)
        state = self._states.get(key)

        if state is not None:
            return state

        try:
            state = (
                MediKioskClinicalAI()
                if MediKioskClinicalAI
                else None
            )
        except Exception:
            state = None

        self._states[key] = (
            state or _FallbackState(language)
        )

        return self._states[key]

    def _hydrate_state(
        self,
        db,
        session,
        state,
    ):
        history = (
            db.query(ClinicalHistory)
            .filter(
                ClinicalHistory.history_session_id
                == session.id
            )
            .first()
        )

        state.clinical_data = (
            dict(history.clinical_data or {})
            if history
            else {}
        )

        ai_questions = (
            db.query(SessionQuestion)
            .filter(
                SessionQuestion.history_session_id
                == session.id,
                SessionQuestion.source
                == "ai",
            )
            .order_by(
                SessionQuestion.created_at.asc()
            )
            .all()
        )

        state.questions_asked = [
            q.question_text
            for q in ai_questions
        ]

        state.collected_topics = [
            q.information_needed
            for q in ai_questions
            if q.information_needed
        ]

    def _check_consent(
        self,
        db,
        user_id,
        sid,
        field,
    ):
        if not has_consent(
            db,
            user_id,
            sid,
            field,
        ):
            raise ValueError(
                f"{field.upper()}_CONSENT_REQUIRED"
            )

    def process(
        self,
        db,
        user_id,
        sid,
        text,
        language,
        input_mode="text",
    ):
        session = self._owned(
            db,
            user_id,
            sid,
        )

        if not session:
            raise ValueError(
                "HISTORY_SESSION_NOT_FOUND"
            )

        self._check_consent(
            db,
            user_id,
            sid,
            "ai_processing_consent",
        )

        lang = language or session.language

        state = self._state(
            sid,
            lang,
        )

        self._hydrate_state(
            db,
            session,
            state,
        )

        try:
            result = state.process_answer(
                text,
                lang,
            )

        except Exception:
            state = _FallbackState(
                lang,
                getattr(
                    state,
                    "clinical_data",
                    {},
                ) or {},
            )

            self._states[
                str(sid)
            ] = state

            result = state.process_answer(
                text,
                lang,
            )

        self._persist(
            db,
            session,
            text,
            input_mode,
            result.get(
                "clinical_data",
                {},
            ),
            lang,
        )

        next_q = result.get(
            "next_question"
        )

        topic = result.get(
            "information_needed"
        )

        if (
            next_q
            and not self._ai_question_exists(
                db,
                session.id,
                next_q,
                topic,
            )
        ):
            sq = SessionQuestion(
                history_session_id=session.id,
                question_text=next_q,
                information_needed=topic,
                question_type="text",
                language=lang,
                required=False,
                source="ai",
                display_order=(
                    self._next_ai_display_order(
                        db,
                        session.id,
                    )
                ),
            )

            db.add(sq)
            db.commit()
            db.refresh(sq)

        return result

    def complete(
        self,
        db,
        user_id,
        sid,
    ):
        session = self._owned(
            db,
            user_id,
            sid,
        )

        if not session:
            raise ValueError(
                "HISTORY_SESSION_NOT_FOUND"
            )

        self._check_consent(
            db,
            user_id,
            sid,
            "ai_processing_consent",
        )

        state = self._state(
            sid,
            session.language,
        )

        self._hydrate_state(
            db,
            session,
            state,
        )

        try:
            result = state.complete_interview()

        except Exception:
            result = _FallbackState(
                session.language,
                getattr(
                    state,
                    "clinical_data",
                    {},
                ) or {},
            ).complete_interview()

        clinical_data = (
            self._enrich_with_patient_profile(
                db,
                session,
                result.get(
                    "clinical_data",
                    {},
                ),
            )
        )

        flags = (
            result.get(
                "safety",
                {},
            ).get(
                "red_flags",
                [],
            )
        )

        summary = result.get(
            "summary",
            {},
        )

        session.status = "completed"

        self._save_history(
            db,
            session.id,
            clinical_data,
        )

        max_version = (
            db.query(
                func.max(
                    ClinicalSummary.version
                )
            )
            .filter(
                ClinicalSummary.history_session_id
                == session.id
            )
            .scalar()
            or 0
        )

        version = int(max_version) + 1

        cs = ClinicalSummary(
            history_session_id=session.id,
            summary_data=summary,
            red_flags=flags,
            severity=_severity(flags),
            version=version,
            model_name=self.MODEL,
            model_version=self.MODEL,
            prompt_version=self.PROMPT_VERSION,
            component="clinical_summary",
            language=session.language,
        )

        db.add(cs)
        db.commit()
        db.refresh(cs)

        return {
            "clinical_data": clinical_data,
            "safety": {
                "red_flags": flags,
            },
            "summary": summary,
            "summary_id": cs.summary_id,
            "version": version,
        }

    def red_flags(
        self,
        db,
        user_id,
        sid,
    ):
        session = self._owned(
            db,
            user_id,
            sid,
        )

        if not session:
            raise ValueError(
                "HISTORY_SESSION_NOT_FOUND"
            )

        self._check_consent(
            db,
            user_id,
            sid,
            "ai_processing_consent",
        )

        data = self._history(
            db,
            session.id,
        )

        # Always run deterministic fallback
        # safety detection.
        fallback_flags = _fallback_flags(
            data
        )

        try:
            from ai.safety import SafetyEngine

            engine = SafetyEngine()

            raw = engine.check_red_flags(
                data
            )

            parsed = json.loads(raw)

            flags = parsed.get(
                "red_flags",
                [],
            )

            if not isinstance(
                flags,
                list,
            ):
                flags = []

            # Gemini may return an empty list
            # even when the history contains an
            # urgent symptom. Never allow that
            # result to hide a deterministic
            # safety flag.
            if fallback_flags:
                existing_text = json.dumps(
                    flags,
                    ensure_ascii=False,
                ).lower()

                for fallback_flag in fallback_flags:
                    fallback_name = str(
                        fallback_flag.get(
                            "flag",
                            "",
                        )
                    ).lower()

                    if (
                        fallback_name
                        not in existing_text
                    ):
                        flags.append(
                            fallback_flag
                        )

            return {
                "red_flags": flags,
                "severity": _severity(
                    flags
                ),
            }

        except Exception:
            return {
                "red_flags": fallback_flags,
                "severity": _severity(
                    fallback_flags
                ),
            }

    def extract_document(
        self,
        db,
        user_id,
        document,
    ):
        self._check_consent(
            db,
            user_id,
            document.history_session_id,
            "document_consent",
        )

        self._check_consent(
            db,
            user_id,
            document.history_session_id,
            "ai_processing_consent",
        )

        session = self._owned(
            db,
            user_id,
            document.history_session_id,
        )

        if not session:
            raise ValueError(
                "HISTORY_SESSION_NOT_FOUND"
            )

        from database.models import OCRResult

        ocr = (
            db.query(OCRResult)
            .filter(
                OCRResult.document_id
                == document.document_id
            )
            .order_by(
                OCRResult.created_at.desc()
            )
            .first()
        )

        if (
            not ocr
            or not ocr.raw_ocr_text.strip()
        ):
            raise ValueError(
                "OCR_RESULT_NOT_FOUND"
            )

        history = self._history(
            db,
            session.id,
        )

        provider = "fallback"
        extracted = None

        try:
            from ai.extractor import MediKioskAI

            model = MediKioskAI()

            raw = model.extract(
                ocr.raw_ocr_text,
                ocr.language
                or session.language,
                history,
            )

            extracted = json.loads(raw)

            provider = self.MODEL

        except Exception:
            extracted = _extract(
                ocr.raw_ocr_text
            )

        merged = merge_clinical_data(
            history,
            extracted,
        )

        self._save_history(
            db,
            session.id,
            merged,
        )

        row = AIExtraction(
            history_session_id=session.id,
            document_id=document.document_id,
            extracted_data=extracted,
            source="document_ocr",
            input_type="ocr",
            model_name=(
                self.MODEL
                if provider == self.MODEL
                else "deterministic-fallback"
            ),
            model_version=(
                self.MODEL
                if provider == self.MODEL
                else "1"
            ),
            prompt_version=(
                self.PROMPT_VERSION
                if provider == self.MODEL
                else "fallback-v1"
            ),
            component="document_extraction",
            language=(
                ocr.language
                or session.language
            ),
        )

        db.add(row)
        db.commit()
        db.refresh(row)

        return (
            row,
            merged,
            provider,
        )

    def correct(
        self,
        db,
        user_id,
        data,
    ):
        session = self._owned(
            db,
            user_id,
            data.session_id,
        )

        if not session:
            raise ValueError(
                "HISTORY_SESSION_NOT_FOUND"
            )

        self._check_consent(
            db,
            user_id,
            data.session_id,
            "ai_processing_consent",
        )

        extraction = (
            db.query(AIExtraction)
            .filter(
                AIExtraction.extraction_id
                == data.extraction_id,
                AIExtraction.history_session_id
                == session.id,
            )
            .first()
        )

        if not extraction:
            raise ValueError(
                "AI_EXTRACTION_NOT_FOUND"
            )

        original = (
            extraction.extracted_data
        )

        corrected = json.loads(
            json.dumps(
                original,
                ensure_ascii=False,
            )
        )

        _set_path(
            corrected,
            data.field_path,
            data.corrected_value,
        )

        extraction.extracted_data = corrected

        history = self._history(
            db,
            session.id,
        )

        _set_path(
            history,
            data.field_path,
            data.corrected_value,
        )

        self._save_history(
            db,
            session.id,
            history,
        )

        from database.models import (
            PatientCorrection
        )

        db.add(
            PatientCorrection(
                history_session_id=session.id,
                ai_extraction_id=(
                    extraction.extraction_id
                ),
                field_path=data.field_path,
                original_value=original,
                corrected_value=(
                    data.corrected_value
                ),
            )
        )

        db.commit()

        return {
            "success": True,
            "field_path": data.field_path,
            "corrected_value": (
                data.corrected_value
            ),
        }

    def _persist(
        self,
        db,
        session,
        text,
        input_mode,
        data,
        language,
    ):
        payload = dict(data or {})

        session_info = dict(
            payload.get("session") or {}
        )

        session_info["language"] = language

        sources = list(
            session_info.get(
                "input_sources"
            ) or []
        )

        if input_mode not in sources:
            sources.append(input_mode)

        session_info[
            "input_sources"
        ] = sources

        payload["session"] = session_info

        patient = (
            db.query(Patient)
            .filter(
                Patient.id
                == session.patient_id
            )
            .first()
        )

        if patient:
            profile = dict(
                payload.get("patient") or {}
            )

            profile["patient_id"] = str(
                patient.id
            )

            payload["patient"] = profile

        # Remove duplicate symptom entries
        # while preserving the most informative
        # version of each symptom.
        symptoms = payload.get(
            "symptoms"
        )

        if isinstance(
            symptoms,
            list,
        ):
            unique = {}

            for item in symptoms:
                if not isinstance(
                    item,
                    dict,
                ):
                    continue

                name = str(
                    item.get(
                        "name",
                        "",
                    )
                ).strip().lower()

                if not name:
                    continue

                existing = unique.get(
                    name
                )

                if existing is None:
                    unique[name] = dict(
                        item
                    )
                    continue

                merged = dict(
                    existing
                )

                for key, value in item.items():
                    if value not in (
                        None,
                        "",
                        [],
                        {},
                    ):
                        merged[key] = value

                unique[name] = merged

            payload["symptoms"] = list(
                unique.values()
            )

        self._save_history(
            db,
            session.id,
            payload,
        )

        db.add(
            AIExtraction(
                history_session_id=session.id,
                extracted_data=payload,
                source="patient_response",
                input_type=input_mode,
                model_name=self.MODEL,
                model_version=self.MODEL,
                prompt_version=self.PROMPT_VERSION,
                component="clinical_ai",
                language=language,
            )
        )

        db.commit()

    @staticmethod
    def _ai_question_exists(
        db,
        sid,
        text,
        topic,
    ):
        q = (
            db.query(SessionQuestion)
            .filter(
                SessionQuestion.history_session_id
                == sid,
                SessionQuestion.source
                == "ai",
                SessionQuestion.question_text
                == text,
            )
        )

        if topic:
            q = q.filter(
                SessionQuestion.information_needed
                == topic
            )

        return q.first() is not None

    @staticmethod
    def _next_ai_display_order(
        db,
        sid,
    ):
        value = (
            db.query(
                func.max(
                    SessionQuestion.display_order
                )
            )
            .filter(
                SessionQuestion.history_session_id
                == sid
            )
            .scalar()
            or 0
        )

        return int(value) + 1

    @staticmethod
    def _owned(
        db,
        user_id,
        sid,
    ):
        try:
            uid = UUID(
                str(user_id)
            )

            session_id = UUID(
                str(sid)
            )

        except (
            ValueError,
            TypeError,
        ):
            return None

        return (
            db.query(HistorySession)
            .join(
                Patient,
                Patient.id
                == HistorySession.patient_id,
            )
            .filter(
                HistorySession.id
                == session_id,
                Patient.user_id
                == uid,
            )
            .first()
        )

    @staticmethod
    def _history(
        db,
        sid,
    ):
        h = (
            db.query(ClinicalHistory)
            .filter_by(
                history_session_id=sid
            )
            .first()
        )

        return (
            dict(
                h.clinical_data or {}
            )
            if h
            else {}
        )

    @staticmethod
    def _save_history(
        db,
        sid,
        data,
    ):
        h = (
            db.query(ClinicalHistory)
            .filter_by(
                history_session_id=sid
            )
            .first()
        )

        if not h:
            h = ClinicalHistory(
                history_session_id=sid,
                clinical_data=data,
            )

            db.add(h)

        else:
            h.clinical_data = data

        db.commit()

    @staticmethod
    def _enrich_with_patient_profile(
        db,
        session,
        data,
    ):
        patient = (
            db.query(Patient)
            .filter(
                Patient.id
                == session.patient_id
            )
            .first()
        )

        if not patient:
            return data

        out = dict(data or {})

        profile = dict(
            out.get("patient") or {}
        )

        profile.update(
            {
                "patient_id": str(
                    patient.id
                ),
                "gender": patient.gender,
                "height_cm": (
                    float(
                        patient.height_cm
                    )
                    if patient.height_cm
                    is not None
                    else None
                ),
                "weight_kg": (
                    float(
                        patient.weight_kg
                    )
                    if patient.weight_kg
                    is not None
                    else None
                ),
                "date_of_birth": (
                    patient.date_of_birth.isoformat()
                ),
            }
        )

        profile["age"] = _age(
            patient.date_of_birth
        )

        out["patient"] = profile

        return out


class _FallbackState:
    def __init__(
        self,
        language,
        data=None,
    ):
        self.language = language
        self.clinical_data = (
            data or {}
        )
        self.questions_asked = []
        self.collected_topics = []

    def process_answer(
        self,
        text,
        language,
    ):
        d = _extract(text)

        self.clinical_data = (
            merge_clinical_data(
                self.clinical_data,
                d,
            )
        )

        v = self.clinical_data.setdefault(
            "vitals",
            {},
        )

        if (
            v.get("height_cm")
            and v.get("weight_kg")
        ):
            v["bmi"] = calculate_bmi(
                v["height_cm"],
                v["weight_kg"],
            )

        if (
            v.get("temperature_value")
            is not None
            and v.get("temperature_unit")
        ):
            v["temperature_c"] = (
                normalize_temperature(
                    v["temperature_value"],
                    v["temperature_unit"],
                )
            )

        q = _next_fallback_question(
            self.clinical_data,
            self.collected_topics,
        )

        if q:
            self.questions_asked.append(
                q[0]
            )

            self.collected_topics.append(
                q[1]
            )

        return {
            "status": (
                "continue"
                if q
                else "done"
            ),
            "clinical_data": (
                self.clinical_data
            ),
            "next_question": (
                q[0]
                if q
                else None
            ),
            "information_needed": (
                q[1]
                if q
                else None
            ),
        }

    def complete_interview(
        self,
    ):
        flags = _fallback_flags(
            self.clinical_data
        )

        return {
            "clinical_data": (
                self.clinical_data
            ),
            "safety": {
                "red_flags": flags
            },
            "summary": _fallback_summary(
                self.clinical_data,
                flags,
            ),
        }


def _age(dob):
    today = date.today()

    return (
        today.year
        - dob.year
        - (
            (today.month, today.day)
            < (dob.month, dob.day)
        )
    )


def _set_path(
    data,
    field_path,
    value,
):
    parts = [
        p.strip()
        for p in field_path.split(".")
        if p.strip()
    ]

    if (
        not parts
        or any(
            not re.fullmatch(
                r"[A-Za-z0-9_-]+",
                p,
            )
            for p in parts
        )
    ):
        raise ValueError(
            "INVALID_FIELD_PATH"
        )

    cur = data

    for part in parts[:-1]:
        if not isinstance(
            cur,
            dict,
        ):
            raise ValueError(
                "INVALID_FIELD_PATH"
            )

        if (
            part not in cur
            or not isinstance(
                cur[part],
                dict,
            )
        ):
            cur[part] = {}

        cur = cur[part]

    if not isinstance(
        cur,
        dict,
    ):
        raise ValueError(
            "INVALID_FIELD_PATH"
        )

    cur[parts[-1]] = value


def _extract(text):
    t = text.strip()
    l = t.lower()

    d = {
        "chief_complaint": {
            "description": t
        }
    }

    symptoms = []

    for term in [
        "fever",
        "cough",
        "headache",
        "chest pain",
        "breathing difficulty",
        "shortness of breath",
        "vomiting",
        "diarrhea",
        "abdominal pain",
        "dizziness",
        "palpitations",
        "wheezing",
        "sweating",
    ]:
        if term in l:
            symptoms.append(
                {
                    "name": term,
                    "status": "present",
                }
            )

    if symptoms:
        d["symptoms"] = symptoms

    v = {}

    m = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(?:kg|kilograms?)\b",
        l,
    )

    if m:
        v["weight_kg"] = float(
            m.group(1)
        )

    m = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"(?:cm|centimeters?)\b",
        l,
    )

    if m:
        v["height_cm"] = float(
            m.group(1)
        )

    m = re.search(
        r"(\d+(?:\.\d+)?)\s*"
        r"°?\s*(fahrenheit|celsius|[fc])\b",
        l,
    )

    if m:
        unit = m.group(2)

        v["temperature_value"] = float(
            m.group(1)
        )

        v["temperature_unit"] = (
            unit.upper()[0]
        )

    if v:
        d["vitals"] = v

    m = re.search(
        r"(?:for|since)\s+"
        r"(\d+\s+"
        r"(?:day|days|week|weeks|month|months|"
        r"year|years))",
        l,
    )

    if m:
        d[
            "chief_complaint"
        ]["duration"] = m.group(1)

    cond = [
        x
        for x in [
            "diabetes",
            "hypertension",
            "asthma",
        ]
        if x in l
    ]

    if cond:
        d["medical_history"] = {
            "conditions": cond
        }

    life = {}

    if "smok" in l:
        life["smoking"] = not any(
            x in l
            for x in [
                "do not smoke",
                "dont smoke",
                "don't smoke",
            ]
        )

    if "alcohol" in l:
        life["alcohol"] = not any(
            x in l
            for x in [
                "no alcohol",
                "dont drink",
                "don't drink",
            ]
        )

    if life:
        d["lifestyle"] = life

    return d


def _next_fallback_question(
    data,
    collected,
):
    cc = str(
        (
            data.get(
                "chief_complaint"
            )
            or {}
        ).get(
            "description",
            "",
        )
    ).lower()

    topics = []

    if (
        "chest pain" in cc
        or "chest" in cc
    ):
        topics = [
            "duration",
            "severity",
            "breathing difficulty",
            "sweating",
            "dizziness",
        ]

    elif "fever" in cc:
        topics = [
            "duration",
            "temperature",
            "chills",
            "cough",
            "breathing difficulty",
        ]

    elif "headache" in cc:
        topics = [
            "duration",
            "severity",
            "location",
            "vomiting",
            "vision changes",
        ]

    else:
        topics = [
            "duration",
            "severity",
            "symptoms",
            "medical history",
            "medications",
            "allergies",
        ]

    v = data.get(
        "vitals",
        {},
    )

    if (
        "height" not in collected
        and not v.get("height_cm")
    ):
        return (
            "What is your height in centimeters?",
            "height",
        )

    if (
        "weight" not in collected
        and not v.get("weight_kg")
    ):
        return (
            "What is your weight in kilograms?",
            "weight",
        )

    for x in topics:
        if (
            x not in collected
            and not _topic_present(
                data,
                x,
            )
        ):
            return (
                f"Please tell me about your {x}.",
                x,
            )

    return None


def _topic_present(
    data,
    topic,
):
    if topic == "duration":
        return bool(
            (
                data.get(
                    "chief_complaint"
                )
                or {}
            ).get(
                "duration"
            )
        )

    if topic == "severity":
        return bool(
            (
                data.get(
                    "chief_complaint"
                )
                or {}
            ).get(
                "severity"
            )
        )

    if topic == "temperature":
        v = data.get(
            "vitals"
        ) or {}

        return (
            v.get(
                "temperature_value"
            )
            is not None
            or v.get(
                "temperature_c"
            )
            is not None
        )

    text = json.dumps(
        data,
        ensure_ascii=False,
    ).lower()

    return (
        topic.replace(
            "_",
            " ",
        ).lower()
        in text
    )


def _fallback_flags(data):
    s = json.dumps(
        data,
        ensure_ascii=False,
    ).lower()

    flags = []

    urgent = [
        "chest pain",
        "breathing difficulty",
        "shortness of breath",
        "blood in sputum",
        "sudden weakness",
        "unconscious",
        "severe bleeding",
    ]

    if any(
        x in s
        for x in urgent
    ):
        flags.append(
            {
                "flag": (
                    "Potential urgent symptom reported"
                ),
                "severity": "high",
                "reason": (
                    "The history contains information "
                    "that may require prompt clinical "
                    "attention."
                ),
                "source": "patient",
            }
        )

    return flags


def _severity(flags):
    severities = {
        str(
            f.get(
                "severity",
                "",
            )
        ).lower()
        for f in flags
        if isinstance(
            f,
            dict,
        )
    }

    if "high" in severities:
        return "high"

    if "medium" in severities:
        return "medium"

    return "low"


def _fallback_summary(
    data,
    flags,
):
    return {
        "patient": data.get(
            "patient",
            {},
        ),
        "chief_complaint": data.get(
            "chief_complaint",
            {},
        ),
        "symptoms": data.get(
            "symptoms",
            [],
        ),
        "medical_history": data.get(
            "medical_history",
            {},
        ),
        "medications": data.get(
            "medications",
            [],
        ),
        "allergies": data.get(
            "allergies",
            [],
        ),
        "family_history": data.get(
            "family_history",
            [],
        ),
        "lifestyle": data.get(
            "lifestyle",
            {},
        ),
        "ocr_information": data.get(
            "ocr_information",
            {},
        ),
        "complaint_specific_details": data.get(
            "complaint_specific_details",
            {},
        ),
        "additional_information": data.get(
            "additional_information",
            "",
        ),
        "missing_information": data.get(
            "missing_information",
            [],
        ),
        "safety_flags": flags,
        "conversation_summary": str(
            data.get(
                "chief_complaint",
                {},
            ).get(
                "description",
                "",
            )
        ).strip(),
    }