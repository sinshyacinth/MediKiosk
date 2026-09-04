"""
Shared database access for the OCR service.

The database/ package lives as a sibling folder to backend/ in the repo:

    MediKiosk/
    ├── backend/        <- this file lives here
    └── database/
        ├── database.py     (exports engine, SessionLocal, Base)
        └── models/
            └── __init__.py (exports Document, OCRResult)

We add database/ to sys.path so the imports below resolve exactly the way
the DB team specified: `from database import SessionLocal` and
`from models import Document, OCRResult`.

There is currently no shared get_db() in database/database.py, so this
file provides one locally. If the DB team adds their own later, swap the
import below for theirs and delete the local definition.
"""

import sys
from pathlib import Path
from contextlib import contextmanager

# backend/db.py -> repo_root/database
DATABASE_PACKAGE_DIR = Path(__file__).resolve().parent.parent / "database"
sys.path.append(str(DATABASE_PACKAGE_DIR))

from database import SessionLocal  # noqa: E402  (import after sys.path edit, intentional)
from models import Document, OCRResult  # noqa: E402


@contextmanager
def get_db():
    """Yields a SQLAlchemy session and guarantees it gets closed afterward,
    even if an error happens while using it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
