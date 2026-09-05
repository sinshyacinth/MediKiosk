from pathlib import Path
import pytest

from PIL import Image, ImageDraw
import pytesseract

from app.integrations.ocr.engine import extract_text


def _tesseract_available():
    try:
        return bool(pytesseract.get_tesseract_version())
    except Exception:
        return False


def test_ocr_engine_rejects_nonexistent_file():
    with pytest.raises(Exception):
        extract_text(str(Path("does-not-exist.png")))


def test_image_ocr_works_when_tesseract_is_available(tmp_path):
    if not _tesseract_available():
        pytest.skip("Tesseract is not installed or not available on PATH")
    image_path = tmp_path / "ocr.png"
    image = Image.new("RGB", (900, 220), "white")
    draw = ImageDraw.Draw(image)
    draw.text((30, 60), "Patient weight 70 kg", fill="black")
    image.save(image_path)
    text, method, pages = extract_text(str(image_path))
    assert pages == 1
    assert method == "tesseract_image"
    assert "70" in text
