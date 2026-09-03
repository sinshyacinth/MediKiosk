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