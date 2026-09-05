import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
ROOT=Path(__file__).resolve().parent.parent; load_dotenv(ROOT/'.env')
DATABASE_URL=os.getenv('DATABASE_URL','')
Base=declarative_base(); engine=None; SessionLocal=None

def get_engine():
    global engine,SessionLocal
    if engine is not None:return engine
    if not DATABASE_URL: raise RuntimeError('DATABASE_URL is not set. Create .env from .env.example.')
    engine=create_engine(DATABASE_URL,pool_pre_ping=True,future=True)
    SessionLocal=sessionmaker(bind=engine,autoflush=False,autocommit=False,future=True)
    return engine

def get_session():
    get_engine(); return SessionLocal()
