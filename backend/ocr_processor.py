"""
OCR extraction logic.

- PDFs: try pulling embedded text first (fast, exact - works for
  digitally-generated PDFs, e.g. exported lab reports). If that yields
  nothing usable, fall back to rendering pages as images and running
  Tesseract (needed for scanned/photographed PDFs).
- Images (jpg/png): straight to Tesseract.

External dependencies (NOT installed via pip -- see setup notes):
  - Tesseract OCR engine must be installed on the machine.
  - Poppler must be installed for pdf2image to render PDF pages.
"""

from pathlib import Path

import pytesseract
from PIL import Image
from pypdf import PdfReader
from pdf2image import convert_from_path

# --- Windows setup ---
# If Tesseract / Poppler aren't on your system PATH, point directly at
# them here instead:
#
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler\poppler-26.02.0\Library\bin"  # e.g. r"C:\poppler-24.xx\Library\bin"

# A PDF page with fewer than this many extracted characters is treated
# as "no real embedded text" and gets OCR'd instead.
MIN_EMBEDDED_TEXT_LENGTH = 20


def extract_text(file_path: str) -> str:
    path = Path(file_path)

    if path.suffix.lower() == ".pdf":
        return _extract_from_pdf(path)

    return _extract_from_image(path)


def _extract_from_image(path: Path) -> str:
    image = Image.open(path)
    return pytesseract.image_to_string(image).strip()


def _extract_from_pdf(path: Path) -> str:
    reader = PdfReader(str(path))
    embedded_text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()

    if len(embedded_text) > MIN_EMBEDDED_TEXT_LENGTH:
        return embedded_text

    # Likely a scanned PDF with no embedded text layer -- render each
    # page to an image and OCR it instead.
    pages = convert_from_path(str(path), poppler_path=POPPLER_PATH)
    ocr_text = "\n".join(pytesseract.image_to_string(page) for page in pages)
    return ocr_text.strip()
