from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import ALLOWED_ORIGINS, UPLOAD_DIR
from app.routers import (
    ai,
    auth,
    consent,
    doctor,
    documents,
    history,
    interoperability,
    ocr,
    patients,
    summary,
    translation,
    voice,
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="MediKiosk API",
    version="1.1.0",
    description=(
        "Integrated backend for the MediKiosk patient case-taking system, "
        "combining the teammate FastAPI, database, clinical AI, OCR, voice "
        "and interoperability components."
    ),
)

origins = ALLOWED_ORIGINS if ALLOWED_ORIGINS != ["*"] else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=origins != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

for module in [
    auth,
    patients,
    consent,
    history,
    ai,
    documents,
    ocr,
    translation,
    voice,
    doctor,
    summary,
    interoperability,
]:
    app.include_router(module.router, prefix="/api")


@app.get("/")
def root():
    return {"message": "MediKiosk Backend Running", "version": app.version}


@app.get("/api/test")
def test_connection():
    return {"status": "success", "message": "Frontend can connect to MediKiosk backend"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health_check():
    from database.database import get_session

    try:
        from sqlalchemy import text

        db = get_session()
        try:
            db.execute(text("SELECT 1"))
            return {"status": "healthy", "database": "connected"}
        finally:
            db.close()
    except Exception as exc:
        return {"status": "unhealthy", "database": "unavailable", "error": str(exc)}
