from pathlib import Path
import os
import shutil

from pypdf import PdfReader
from PIL import Image
import pytesseract
from pdf2image import convert_from_path

from app.core.config import OCR_LANG, TESSERACT_CMD, POPPLER_PATH


def _configure_tesseract() -> None:
    candidates = []
    if TESSERACT_CMD:
        candidates.append(TESSERACT_CMD)
    env_cmd = os.getenv("TESSERACT_CMD")
    if env_cmd:
        candidates.append(env_cmd)
    discovered = shutil.which("tesseract")
    if discovered:
        candidates.append(discovered)
    if os.name == "nt":
        candidates.extend([
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        ])
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            pytesseract.pytesseract.tesseract_cmd = str(candidate)
            return


_configure_tesseract()


def _ensure_tesseract() -> None:
    try:
        pytesseract.get_tesseract_version()
    except Exception as exc:
        raise RuntimeError(
            "Tesseract OCR is not installed or not available. "
            "Install Tesseract and either add it to PATH or set TESSERACT_CMD in .env."
        ) from exc


def extract_text(file_path: str):
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"OCR input file not found: {file_path}")

    if path.suffix.lower() == ".pdf":
        reader = PdfReader(str(path))
        embedded = "\n".join(p.extract_text() or "" for p in reader.pages).strip()
        if len(embedded) >= 20:
            return embedded, "embedded_pdf_text", len(reader.pages)
        _ensure_tesseract()
        pages = convert_from_path(str(path), poppler_path=POPPLER_PATH or None)
        text = "\n".join(
            pytesseract.image_to_string(page, lang=OCR_LANG) for page in pages
        ).strip()
        return text, "tesseract_pdf", len(pages)

    _ensure_tesseract()
    with Image.open(path) as image:
        text = pytesseract.image_to_string(image, lang=OCR_LANG).strip()
    return text, "tesseract_image", 1
