import os
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from backend.app.core.config import settings
from backend.app.core.logging import logger

def get_engine():
    db_url = settings.DATABASE_URL
    if settings.ENV == "testing":
        return create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool
        )
    
    # Try configured DATABASE_URL, then local PostgreSQL, then SQLite file fallback
    candidate_urls = [db_url]
    if settings.DATABASE_URL_LOCAL and settings.DATABASE_URL_LOCAL != db_url:
        candidate_urls.append(settings.DATABASE_URL_LOCAL)
    candidate_urls.append(settings.SQLITE_FALLBACK_URL)

    for target_url in candidate_urls:
        try:
            if target_url.startswith("postgresql"):
                eng = create_engine(
                    target_url,
                    pool_pre_ping=True,
                    connect_args={"connect_timeout": 2}
                )
                with eng.connect() as conn:
                    pass
                return eng
            else:
                return create_engine(
                    target_url,
                    connect_args={"check_same_thread": False} if "sqlite" in target_url else {}
                )
        except Exception:
            continue

    return create_engine(
        settings.SQLITE_FALLBACK_URL,
        connect_args={"check_same_thread": False}
    )

engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    """Database session dependency for FastAPI routes."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
