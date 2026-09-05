# MediKiosk Backend Final

This is the clean, integrated backend built from the original teammate ZIPs:

- `backend-api-final`: FastAPI API structure, authentication, patients, consent and history contracts.
- `backend-database-final`: PostgreSQL/SQLAlchemy models, Alembic migrations and question seeding.
- `ai-ml-final`: Gemini clinical extraction, adaptive questioning, safety screening, summary generation, clinical-data merging and deterministic vital calculations.
- `voice-final`: browser SpeechRecognition/SpeechSynthesis integration boundary and Tesseract/PDF OCR implementation.

## Integrated flow

1. Patient registers or logs in.
2. Patient profile is stored in PostgreSQL.
3. A history session is created and initialized with patient/session metadata.
4. Consent is recorded against the patient/session.
5. Voice or text input is accepted by the API.
6. With AI consent, the clinical AI extracts structured information and generates the next adaptive question.
7. Height/weight are used for deterministic BMI calculation; Fahrenheit/Celsius temperature is normalized deterministically.
8. With document consent, PDF/image documents are stored and OCR is persisted.
9. OCR text can be passed through the teammate clinical extractor and merged into the session history.
10. Safety screening produces red flags without diagnosing or prescribing.
11. Interview completion creates versioned clinical summaries.
12. Patient corrections are persisted in `patient_corrections`.
13. Doctor endpoints expose patient/session/summary data for authorized doctor/admin users.
14. FHIR and ABDM adapter endpoints expose consent-gated export payloads.

## Gemini

The teammate clinical AI model is preserved as `gemini-3.5-flash-lite`. This model is currently listed as a stable Gemini model. The code uses the current Interactions API structured-output format used by the Google Gen AI Python SDK.

If Gemini is unavailable or the API call fails, the backend falls back to deterministic extraction/safety/summary logic so local API/database testing can still proceed. The fallback is not a replacement for the full clinical Gemini behavior.

## Setup

From this folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
copy .env.example .env
```

Edit `.env` and set at least:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/medikiosk
JWT_SECRET_KEY=use-a-long-random-secret
GEMINI_API_KEY=your-gemini-key
```

For Windows OCR, set these if the programs are not already on PATH:

```env
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
POPPLER_PATH=C:\poppler\Library\bin
```

For English OCR use `OCR_LANG=eng`. For another Tesseract-installed language, set its Tesseract language code, for example `hin` for Hindi.

## Database

Run from the backend root:

```powershell
alembic -c database/alembic.ini upgrade head
python database/seed_questions.py
```

The migration chain has one head and creates the 13 teammate database tables.

## Start the API

```powershell
uvicorn main:app --reload
```

Then open:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/health/db`
- `http://127.0.0.1:8000/docs`

## Automated checks included

Run:

```powershell
pytest -q
```

The included test suite covers import/OpenAPI contracts, public API endpoints, ORM response validation, teammate AI utility compatibility, security round-trips, FHIR attachment encoding, fallback clinical extraction and real local image OCR when Tesseract is available.

## Important integration boundaries

- Voice recognition and speech synthesis remain browser-side because that is what the original voice teammate implemented. `/api/voice/transcript` accepts the browser transcript and the frontend can then send it to `/api/ai/process`.
- FHIR and ABDM modules are local, consent-gated adapter payloads. They do not claim to perform a live ABDM network transaction.
- PostgreSQL and Gemini require the user's real environment/API credentials, so those live external systems cannot be exercised inside this isolated build environment.
- Scanned-PDF OCR requires Poppler in addition to Tesseract.
