"""
MediKiosk OCR Backend
Entry point for the FastAPI application.
Owned by: Member 6 (OCR / Voice / Multilingual)
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ocr_routes import router as ocr_router

app = FastAPI(title="MediKiosk OCR Service")

# Allow the kiosk page (port 5500) and the mobile page (any device on the
# LAN) to call this API during development. Tighten allow_origins before
# this goes anywhere near production.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ocr_router, prefix="/api")


@app.get("/")
def health_check():
    return {"status": "MediKiosk OCR service is running"}
