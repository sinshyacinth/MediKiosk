# MediKiosk Database Design

## Project

MediKiosk Healthcare Assistance System

## Database

PostgreSQL

## ORM

SQLAlchemy

## Database Responsibility

The database stores patient accounts, patient profiles, consent records,
clinical history sessions, questions, answers, medical documents, OCR
results, AI extraction results, patient corrections, and clinical summaries.

---

# Database Entities

The MediKiosk database will contain the following main entities:

1. users
2. patients
3. consent_records
4. history_sessions
5. clinical_history
6. questions
7. session_questions
8. answers
9. documents
10. ocr_results
11. ai_extractions
12. patient_corrections
13. clinical_summaries

---

# Entity Descriptions

## 1. users

Stores application authentication and account information.

Examples:
- username
- phone
- email
- password hash
- role
- account status
- last login

---

## 2. patients

Stores patient profile and demographic information.

Examples:
- name
- date of birth
- gender
- phone
- email
- address
- blood group
- height
- weight
- ABHA ID

---

## 3. consent_records

Stores patient consent and preserves consent history.

Examples:
- consent version
- consent timestamp
- voice consent
- document consent
- AI processing consent
- hospital sharing consent
- ABDM sharing consent

---

## 4. history_sessions

Represents one patient medical-history collection session.

A patient can have multiple history sessions.

---

## 5. clinical_history

Stores the accumulated clinical information for a history session.

Flexible clinical information will primarily be stored as JSONB.

Examples:
- chief complaint
- symptoms
- medical history
- medications
- allergies
- family history
- lifestyle
- OCR information
- complaint-specific details
- missing information
- safety flags
- conversation summary

---

## 6. questions

Stores reusable/static questions.

These questions form the reusable question bank.

---

## 7. session_questions

Stores the actual questions presented during a particular history session.

Both static and AI-generated questions are stored here.

Every actual question receives a unique UUID.

AI-generated questions do not need to exist in the reusable questions table.

---

## 8. answers

Stores patient responses to session questions.

Every answer is linked to the specific session question whenever possible.

Answers may originate from:
- touch
- text
- voice

---

## 9. documents

Stores metadata for uploaded medical documents.

Examples:
- filename
- document type
- file type
- file size
- storage path
- processing status
- upload timestamp

The actual document binary does not need to be stored directly in PostgreSQL for the prototype.

---

## 10. ocr_results

Stores the original output produced by the OCR system.

The original OCR result must be preserved and should not be silently overwritten.

---

## 11. ai_extractions

Stores structured information extracted/interpreted by AI from OCR or other inputs.

The extracted clinical information will primarily use JSONB.

AI metadata will also be stored, including:
- model name
- model version
- prompt version
- component
- language
- creation timestamp

---

## 12. patient_corrections

Stores corrections made by the patient to AI-extracted information.

Original AI extraction must be preserved.

The system should retain:
- original value
- corrected value
- field path
- correction timestamp

---

## 13. clinical_summaries

Stores doctor-facing clinical summaries.

Summary data will primarily use JSONB.

Multiple summary versions must be preserved.

Example:

Summary v1
Summary v2
Summary v3

Older summaries must not be overwritten.

AI metadata should also be preserved.

---

# Important Database Principles

## UUIDs

Primary identifiers should use UUIDs.

## Timestamps

Timestamp fields should use PostgreSQL TIMESTAMPTZ where appropriate.

## JSONB

JSONB should be used for flexible clinical and AI-generated structures.

## Foreign Keys

Relationships between entities should use foreign keys.

## Security

Passwords must never be stored as plaintext.

Database credentials must remain in environment variables.

The .env file must never be committed to Git.

## AI Traceability

The system must preserve what the AI asked, what the patient answered,
what the AI extracted, what the patient corrected, and which summary
version was generated.

## Medical Data Preservation

Original OCR results and original AI extractions must not be silently overwritten.
---

# Entity Relationships

## users → patients

One user account can be associated with one patient profile.

Relationship:

users 1 ─── 1 patients

The patients table will contain a foreign key referencing users.

A user account may exist without a patient profile in the future,
because clinician/doctor accounts may also exist.

---

## patients → consent_records

One patient can have multiple consent records.

Relationship:

patients 1 ─── N consent_records

Each consent record belongs to one patient.

Multiple records are preserved so that consent history is not lost.

---

## patients → history_sessions

One patient can have multiple medical history sessions.

Relationship:

patients 1 ─── N history_sessions

Each history session belongs to exactly one patient.

---

## history_sessions → clinical_history

One history session has one accumulated clinical history record.

Relationship:

history_sessions 1 ─── 1 clinical_history

The clinical history belongs to the specific history session.

The clinical data itself will primarily be stored as JSONB.

---

## questions → session_questions

One reusable question can be used in many session question instances.

Relationship:

questions 1 ─── N session_questions

The question_id in session_questions may be NULL when the
question was generated dynamically by AI.

---

## history_sessions → session_questions

One history session can contain many session question instances.

Relationship:

history_sessions 1 ─── N session_questions

Every question actually presented during a session is stored
as a session question.

This includes both static questions and AI-generated questions.

---

## session_questions → answers

One session question can have one or more answer records.

Relationship:

session_questions 1 ─── N answers

Each answer belongs to a specific session question.

This allows the system to preserve answer history and corrections
if needed.

---

## history_sessions → answers

One history session can contain many answers.

Relationship:

history_sessions 1 ─── N answers

Each answer also stores the history session it belongs to.

This allows efficient retrieval of all answers for a session.

---

## patients → documents

One patient can have multiple medical documents.

Relationship:

patients 1 ─── N documents

Each document belongs to one patient.

---

## history_sessions → documents

One history session can contain multiple uploaded documents.

Relationship:

history_sessions 1 ─── N documents

Each document can therefore be associated with the session
during which it was uploaded.

---

## documents → ocr_results

A document can have one or more OCR result records.

Relationship:

documents 1 ─── N ocr_results

Original OCR results should be preserved so that OCR processing
can be rerun or reviewed without losing previous results.

---

## history_sessions → ai_extractions

One history session can have multiple AI extraction records.

Relationship:

history_sessions 1 ─── N ai_extractions

AI extraction records preserve the structured information
produced by the AI.

---

## documents → ai_extractions

One document can have multiple AI extraction records.

Relationship:

documents 1 ─── N ai_extractions

The document reference is optional because AI extraction can also
operate on conversation/history data rather than a document.

---

## ai_extractions → patient_corrections

One AI extraction can have multiple patient corrections.

Relationship:

ai_extractions 1 ─── N patient_corrections

Corrections preserve the original AI value and the value corrected
by the patient.

---

## history_sessions → clinical_summaries

One history session can have multiple clinical summary versions.

Relationship:

history_sessions 1 ─── N clinical_summaries

Each newly generated summary is stored as a new version.

Older summary versions must not be overwritten.

---

# Relationship Summary

users
  └── patients
        ├── consent_records
        ├── history_sessions
        │     ├── clinical_history
        │     ├── session_questions
        │     │     └── answers
        │     ├── documents
        │     │     └── ocr_results
        │     ├── ai_extractions
        │     │     └── patient_corrections
        │     └── clinical_summaries
        │
        └── documents

questions
  └── session_questions
        └── answers
---

# Table Column Definitions

## 1. users

The users table stores authentication and account information.

| Column | Purpose |
|---|---|
| id | Unique identifier for the user |
| username | User ID/username used for account identification |
| phone | Mobile number associated with the account |
| email | Email address associated with the account |
| password_hash | Securely hashed password |
| role | Type of account, such as patient or clinician |
| account_status | Current status of the account |
| created_at | Time when the account was created |
| updated_at | Time when the account was last updated |
| last_login | Time of the user's most recent successful login |

### users column rules

- `id` will be the primary key.
- `id` will use UUID.
- `username` will be unique when provided.
- `phone` will be unique when provided.
- `email` will be unique when provided.
- `password_hash` must contain only the password hash, never the plaintext password.
- `role` identifies the type of application user.
- `account_status` identifies whether the account is active or otherwise restricted.
- `created_at` and `updated_at` will use PostgreSQL TIMESTAMPTZ.
- `last_login` will use PostgreSQL TIMESTAMPTZ and may be NULL before the first successful login.

### Authentication principle

The users table is responsible for authentication/account information.

Patient medical and demographic information will be stored separately
in the patients table.
---

## 2. patients

| Column | Purpose |
|---|---|
| id | Unique patient identifier |
| user_id | Links patient to users table |
| name | Patient full name |
| date_of_birth | Patient date of birth |
| gender | Patient gender |
| phone | Patient contact phone |
| email | Patient contact email |
| address | Patient address |
| blood_group | Patient blood group |
| height_cm | Height in centimeters |
| weight_kg | Weight in kilograms |
| abha_id | ABHA identifier |
| created_at | Patient profile creation time |
| updated_at | Patient profile last update time |

### patients column rules

- `id` is the primary key and uses UUID.
- `user_id` references `users.id`.
- `user_id` is unique for patient profiles.
- `name` is required.
- `date_of_birth` is required.
- `gender` is required.
- `phone` and `email` store patient contact information.
- `address` may be NULL.
- `blood_group` may be NULL.
- `height_cm` and `weight_kg` must be positive when provided.
- `abha_id` must contain a valid 14-digit ABHA identifier when provided.
- `abha_id` should be unique.
- `created_at` and `updated_at` use PostgreSQL TIMESTAMPTZ.
- Age is calculated from `date_of_birth` and is not stored.
---

## 3. consent_records

| Column | Purpose |
|---|---|
| id | Unique consent record identifier |
| patient_id | Patient giving consent |
| history_session_id | Optional session associated with consent |
| consent_given | Overall consent status |
| consent_version | Version of consent agreement |
| consent_timestamp | Time consent was given |
| voice_consent | Consent for voice processing |
| document_consent | Consent for document processing |
| ai_processing_consent | Consent for AI processing |
| hospital_sharing_consent | Consent for hospital sharing |
| abdm_sharing_consent | Consent for ABDM sharing |

### Rules

- `id` is UUID primary key.
- `patient_id` references `patients.id`.
- `history_session_id` references `history_sessions.id` when applicable.
- Consent history must be preserved.
- Consent timestamps use TIMESTAMPTZ.
---

## 4. history_sessions

| Column | Purpose |
|---|---|
| id | Unique history session identifier |
| patient_id | Patient owning the session |
| language | Language used during the session |
| status | Current session status |
| created_at | Session creation time |
| updated_at | Session update time |

### Rules

- `id` is UUID primary key.
- `patient_id` references `patients.id`.
- One patient can have many sessions.
- `language` stores the session language.
- `status` stores the current session state.
- Timestamps use TIMESTAMPTZ.
---

## 5. clinical_history

| Column | Purpose |
|---|---|
| id | Unique clinical history identifier |
| history_session_id | Session associated with the clinical history |
| clinical_data | Accumulated clinical information |
| created_at | Creation time |
| updated_at | Last update time |

### Rules

- `id` is UUID primary key.
- `history_session_id` references `history_sessions.id`.
- `history_session_id` is unique.
- `clinical_data` uses PostgreSQL JSONB.
- Flexible clinical information is stored inside `clinical_data`.
- Timestamps use TIMESTAMPTZ.
---

## 6. questions

| Column | Purpose |
|---|---|
| question_id | Unique reusable question identifier |
| question_text | Question text |
| category | Question category |
| question_type | Type of question |
| language | Question language |
| options | Available options |
| required | Whether answer is required |
| sequence | Default question order |
| is_active | Whether question is currently active |

### Rules

- `question_id` is UUID primary key.
- `options` uses JSONB.
- `question_type` supports text, single_choice, multiple_choice,
  yes_no, number, date, scale, and voice.
- `is_active` controls whether the reusable question is available.
---

## 7. session_questions

| Column | Purpose |
|---|---|
| session_question_id | Unique presented-question identifier |
| history_session_id | Session containing the question |
| question_id | Optional reusable question reference |
| question_text | Actual question presented |
| information_needed | Information the question is trying to collect |
| question_type | Question type |
| language | Question language |
| required | Whether answer is required |
| options | Question options |
| source | Static or AI-generated |
| display_order | Order presented in session |
| created_at | Creation time |

### Rules

- `session_question_id` is UUID primary key.
- `history_session_id` references `history_sessions.id`.
- `question_id` references `questions.question_id` and may be NULL.
- AI-generated questions may have no reusable question record.
- `options` uses JSONB.
- `source` identifies static or AI-generated questions.
- Every actual question presented to a patient receives a UUID.
---

## 8. answers

| Column | Purpose |
|---|---|
| answer_id | Unique answer identifier |
| history_session_id | Session containing the answer |
| session_question_id | Question being answered |
| answer | Patient response |
| answer_type | Type of stored answer |
| selected_option_ids | Selected choice IDs |
| input_mode | Touch, text, or voice |
| answered_at | Time answer was provided |

### Rules

- `answer_id` is UUID primary key.
- `history_session_id` references `history_sessions.id`.
- `session_question_id` references `session_questions.session_question_id`.
- `answer` uses TEXT.
- `selected_option_ids` uses JSONB.
- `input_mode` supports touch, text, and voice.
- Answer history should be preserved.
---

## 9. documents

| Column | Purpose |
|---|---|
| document_id | Unique document identifier |
| patient_id | Patient owning the document |
| history_session_id | Session associated with document |
| filename | Original filename |
| document_type | Medical document category |
| file_type | File/MIME type |
| file_size | File size |
| storage_path | Location of stored file |
| status | Document/OCR processing status |
| page_count | Number of pages |
| uploaded_at | Upload time |
| ocr_completed_at | OCR completion time |
| error_message | Processing error information |

### Rules

- `document_id` is UUID primary key.
- `patient_id` references `patients.id`.
- `history_session_id` references `history_sessions.id`.
- Actual binary files are stored outside PostgreSQL.
- PostgreSQL stores metadata and storage path.
- File size uses an integer/bigint-compatible type.
---

## 10. ocr_results

| Column | Purpose |
|---|---|
| id | Unique OCR result identifier |
| document_id | Document processed by OCR |
| raw_ocr_text | Original OCR output |
| language | OCR language |
| page_count | Number of processed pages |
| created_at | OCR result creation time |

### Rules

- `id` is UUID primary key.
- `document_id` references `documents.document_id`.
- Original OCR output must be preserved.
- `raw_ocr_text` must not be silently overwritten.
- Timestamps use TIMESTAMPTZ.
---

## 11. ai_extractions

| Column | Purpose |
|---|---|
| extraction_id | Unique AI extraction identifier |
| history_session_id | Related history session |
| document_id | Optional source document |
| extracted_data | Structured AI extraction |
| source | Source of extracted information |
| input_type | Type of AI input |
| model_name | AI model name |
| model_version | AI model version |
| prompt_version | Prompt version |
| component | AI component |
| language | Processing language |
| generated_at | Extraction generation time |

### Rules

- `extraction_id` is UUID primary key.
- `history_session_id` references `history_sessions.id`.
- `document_id` references `documents.document_id` and may be NULL.
- `extracted_data` uses JSONB.
- Original AI extraction must be preserved.
- AI metadata must be preserved.
---

## 12. patient_corrections

| Column | Purpose |
|---|---|
| correction_id | Unique correction identifier |
| history_session_id | Related history session |
| ai_extraction_id | AI extraction being corrected |
| field_path | Location of corrected field |
| original_value | Original AI value |
| corrected_value | Patient-corrected value |
| corrected_at | Correction time |

### Rules

- `correction_id` is UUID primary key.
- `history_session_id` references `history_sessions.id`.
- `ai_extraction_id` references `ai_extractions.extraction_id`.
- Original AI values must be preserved.
- Corrected values must be stored separately.
- `original_value` and `corrected_value` use JSONB.
- `field_path` identifies the corrected clinical field.
---

## 13. clinical_summaries

| Column | Purpose |
|---|---|
| summary_id | Unique summary identifier |
| history_session_id | Session associated with summary |
| summary_data | Structured clinical summary |
| red_flags | Safety/red-flag information |
| severity | Overall severity information |
| version | Summary version number |
| model_name | AI model name |
| model_version | AI model version |
| prompt_version | Prompt version |
| component | AI component |
| language | Summary language |
| generated_at | Summary generation time |

### Rules

- `summary_id` is UUID primary key.
- `history_session_id` references `history_sessions.id`.
- `summary_data` uses JSONB.
- `red_flags` uses JSONB.
- Multiple versions must be preserved.
- A regenerated summary creates a new version.
- Older summaries must not be overwritten.
- AI metadata must be preserved.
- `generated_at` uses TIMESTAMPTZ.
---

# PostgreSQL Data Types

## users

| Column | PostgreSQL Type |
|---|---|
| id | UUID |
| username | VARCHAR(100) |
| phone | VARCHAR(20) |
| email | VARCHAR(255) |
| password_hash | TEXT |
| role | VARCHAR(30) |
| account_status | VARCHAR(30) |
| created_at | TIMESTAMPTZ |
| updated_at | TIMESTAMPTZ |
| last_login | TIMESTAMPTZ |

## patients

| Column | PostgreSQL Type |
|---|---|
| id | UUID |
| user_id | UUID |
| name | VARCHAR(150) |
| date_of_birth | DATE |
| gender | VARCHAR(30) |
| phone | VARCHAR(20) |
| email | VARCHAR(255) |
| address | TEXT |
| blood_group | VARCHAR(5) |
| height_cm | NUMERIC(5,2) |
| weight_kg | NUMERIC(5,2) |
| abha_id | VARCHAR(14) |
| created_at | TIMESTAMPTZ |
| updated_at | TIMESTAMPTZ |

## consent_records

| Column | PostgreSQL Type |
|---|---|
| id | UUID |
| patient_id | UUID |
| history_session_id | UUID |
| consent_given | BOOLEAN |
| consent_version | VARCHAR(50) |
| consent_timestamp | TIMESTAMPTZ |
| voice_consent | BOOLEAN |
| document_consent | BOOLEAN |
| ai_processing_consent | BOOLEAN |
| hospital_sharing_consent | BOOLEAN |
| abdm_sharing_consent | BOOLEAN |

## history_sessions

| Column | PostgreSQL Type |
|---|---|
| id | UUID |
| patient_id | UUID |
| language | VARCHAR(10) |
| status | VARCHAR(30) |
| created_at | TIMESTAMPTZ |
| updated_at | TIMESTAMPTZ |

## clinical_history

| Column | PostgreSQL Type |
|---|---|
| id | UUID |
| history_session_id | UUID |
| clinical_data | JSONB |
| created_at | TIMESTAMPTZ |
| updated_at | TIMESTAMPTZ |

## questions

| Column | PostgreSQL Type |
|---|---|
| question_id | UUID |
| question_text | TEXT |
| category | VARCHAR(100) |
| question_type | VARCHAR(30) |
| language | VARCHAR(10) |
| options | JSONB |
| required | BOOLEAN |
| sequence | INTEGER |
| is_active | BOOLEAN |

## session_questions

| Column | PostgreSQL Type |
|---|---|
| session_question_id | UUID |
| history_session_id | UUID |
| question_id | UUID |
| question_text | TEXT |
| information_needed | TEXT |
| question_type | VARCHAR(30) |
| language | VARCHAR(10) |
| required | BOOLEAN |
| options | JSONB |
| source | VARCHAR(20) |
| display_order | INTEGER |
| created_at | TIMESTAMPTZ |

## answers

| Column | PostgreSQL Type |
|---|---|
| answer_id | UUID |
| history_session_id | UUID |
| session_question_id | UUID |
| answer | TEXT |
| answer_type | VARCHAR(30) |
| selected_option_ids | JSONB |
| input_mode | VARCHAR(20) |
| answered_at | TIMESTAMPTZ |

## documents

| Column | PostgreSQL Type |
|---|---|
| document_id | UUID |
| patient_id | UUID |
| history_session_id | UUID |
| filename | VARCHAR(255) |
| document_type | VARCHAR(50) |
| file_type | VARCHAR(100) |
| file_size | BIGINT |
| storage_path | TEXT |
| status | VARCHAR(30) |
| page_count | INTEGER |
| uploaded_at | TIMESTAMPTZ |
| ocr_completed_at | TIMESTAMPTZ |
| error_message | TEXT |

## ocr_results

| Column | PostgreSQL Type |
|---|---|
| id | UUID |
| document_id | UUID |
| raw_ocr_text | TEXT |
| language | VARCHAR(10) |
| page_count | INTEGER |
| created_at | TIMESTAMPTZ |

## ai_extractions

| Column | PostgreSQL Type |
|---|---|
| extraction_id | UUID |
| history_session_id | UUID |
| document_id | UUID |
| extracted_data | JSONB |
| source | VARCHAR(30) |
| input_type | VARCHAR(30) |
| model_name | VARCHAR(100) |
| model_version | VARCHAR(100) |
| prompt_version | VARCHAR(100) |
| component | VARCHAR(50) |
| language | VARCHAR(10) |
| generated_at | TIMESTAMPTZ |

## patient_corrections

| Column | PostgreSQL Type |
|---|---|
| correction_id | UUID |
| history_session_id | UUID |
| ai_extraction_id | UUID |
| field_path | TEXT |
| original_value | JSONB |
| corrected_value | JSONB |
| corrected_at | TIMESTAMPTZ |

## clinical_summaries

| Column | PostgreSQL Type |
|---|---|
| summary_id | UUID |
| history_session_id | UUID |
| summary_data | JSONB |
| red_flags | JSONB |
| severity | VARCHAR(30) |
| version | INTEGER |
| model_name | VARCHAR(100) |
| model_version | VARCHAR(100) |
| prompt_version | VARCHAR(100) |
| component | VARCHAR(50) |
| language | VARCHAR(10) |
| generated_at | TIMESTAMPTZ |
---

# Database Constraints

## Primary Keys

The following columns are primary keys:

- users.id
- patients.id
- consent_records.id
- history_sessions.id
- clinical_history.id
- questions.question_id
- session_questions.session_question_id
- answers.answer_id
- documents.document_id
- ocr_results.id
- ai_extractions.extraction_id
- patient_corrections.correction_id
- clinical_summaries.summary_id

All primary keys use UUID.

---

## Foreign Keys

### patients

- patients.user_id → users.id

### consent_records

- consent_records.patient_id → patients.id
- consent_records.history_session_id → history_sessions.id

### history_sessions

- history_sessions.patient_id → patients.id

### clinical_history

- clinical_history.history_session_id → history_sessions.id

### session_questions

- session_questions.history_session_id → history_sessions.id
- session_questions.question_id → questions.question_id

### answers

- answers.history_session_id → history_sessions.id
- answers.session_question_id → session_questions.session_question_id

### documents

- documents.patient_id → patients.id
- documents.history_session_id → history_sessions.id

### ocr_results

- ocr_results.document_id → documents.document_id

### ai_extractions

- ai_extractions.history_session_id → history_sessions.id
- ai_extractions.document_id → documents.document_id

### patient_corrections

- patient_corrections.history_session_id → history_sessions.id
- patient_corrections.ai_extraction_id → ai_extractions.extraction_id

### clinical_summaries

- clinical_summaries.history_session_id → history_sessions.id

---

## NOT NULL Constraints

Required fields include:

### users

- id
- password_hash
- role
- account_status
- created_at
- updated_at

At least one login identifier (username, phone, or email) must be
provided by the application.

### patients

- id
- user_id
- name
- date_of_birth
- gender
- created_at
- updated_at

### history_sessions

- id
- patient_id
- language
- status
- created_at
- updated_at

### clinical_history

- id
- history_session_id
- clinical_data
- created_at
- updated_at

### questions

- question_id
- question_text
- question_type
- language
- required
- is_active

### session_questions

- session_question_id
- history_session_id
- question_text
- question_type
- language
- required
- source
- display_order
- created_at

### answers

- answer_id
- history_session_id
- session_question_id
- answered_at

### documents

- document_id
- patient_id
- history_session_id
- filename
- file_type
- file_size
- status
- uploaded_at

### ocr_results

- id
- document_id
- raw_ocr_text
- created_at

### ai_extractions

- extraction_id
- history_session_id
- extracted_data
- model_name
- model_version
- generated_at

### patient_corrections

- correction_id
- history_session_id
- field_path
- original_value
- corrected_value
- corrected_at

### clinical_summaries

- summary_id
- history_session_id
- summary_data
- version
- generated_at

---

## UNIQUE Constraints

The following values should be unique:

- users.username
- users.phone
- users.email
- patients.user_id
- patients.abha_id
- clinical_history.history_session_id

Summary versions must be unique within a history session:

- clinical_summaries(history_session_id, version)

---

## CHECK Constraints

### patients.gender

Allowed values:

- Male
- Female
- Other
- Prefer not to say

### patients.blood_group

Allowed values:

- A+
- A-
- B+
- B-
- AB+
- AB-
- O+
- O-

### patients.height_cm

Must be greater than 0 when provided.

### patients.weight_kg

Must be greater than 0 when provided.

### patients.abha_id

Must contain exactly 14 digits when provided.

### users.role

Prototype roles:

- patient
- clinician
- admin

### users.account_status

Prototype statuses:

- active
- inactive
- suspended

### session_questions.source

Allowed values:

- static
- ai

### answers.input_mode

Allowed values:

- touch
- text
- voice

### documents.status

Allowed values:

- UPLOADING
- UPLOADED
- PROCESSING_OCR
- OCR_COMPLETED
- OCR_FAILED

---

## Deletion Rules

Medical data must not be silently deleted through cascading deletes.

Foreign keys involving medical records should use restrictive
deletion behavior by default.

Historical session data, consent records, OCR results, AI extractions,
corrections, and clinical summaries must be preserved.

If a reusable question is deleted, an existing session question should
remain available for historical purposes.