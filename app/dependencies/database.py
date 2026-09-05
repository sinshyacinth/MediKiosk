from collections.abc import Generator
from database.database import get_session

def get_db()->Generator:
    db=get_session()
    try:yield db
    finally:db.close()
