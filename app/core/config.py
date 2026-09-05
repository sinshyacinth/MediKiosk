import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / '.env')

DATABASE_URL = os.getenv('DATABASE_URL', '')
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'development-only-secret-change-before-production')
JWT_ALGORITHM = 'HS256'
JWT_ACCESS_TOKEN_EXPIRE_SECONDS = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_SECONDS', '3600'))
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite')
UPLOAD_DIR = Path(os.getenv('UPLOAD_DIR', str(ROOT_DIR / 'uploads')))
TESSERACT_CMD = os.getenv('TESSERACT_CMD', '')
POPPLER_PATH = os.getenv('POPPLER_PATH', '')
OCR_LANG = os.getenv('OCR_LANG', 'eng')
MAX_UPLOAD_MB = int(os.getenv('MAX_UPLOAD_MB', '10'))
ALLOWED_ORIGINS = [x.strip() for x in os.getenv('ALLOWED_ORIGINS', '*').split(',') if x.strip()]
