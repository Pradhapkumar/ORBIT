import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Load DATABASE_URL, check for local or fallback to SQLite
DB_URL = os.getenv("DATABASE_URL")

# For local development outside docker or testing, check env variables
if os.getenv("ENV") == "testing":
    DB_URL = "sqlite:///:memory:"
elif not DB_URL:
    # Try local database URL or fallback to SQLite file
    DB_URL = os.getenv("DATABASE_URL_LOCAL", "sqlite:///./orbit.db")

# If SQLite, configuration needs check_same_thread=False
connect_args = {}
if DB_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DB_URL, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
