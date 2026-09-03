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