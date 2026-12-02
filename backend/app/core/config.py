import os
from typing import List
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, field_validator

class Settings(BaseSettings):
    PROJECT_NAME: str = "ORBIT — AI-Powered Patient Health & Organ Traceability System"
    VERSION: str = "1.0.0-phase1"
    API_V1_STR: str = "/api/v1"
    ENV: str = "development"
    DEBUG: bool = True

    # Security
    JWT_SECRET_KEY: str = "orbit_super_secret_jwt_access_key_2026_phase1_safe_dev"
    JWT_REFRESH_SECRET_KEY: str = "orbit_super_secret_jwt_refresh_key_2026_phase1_safe_dev"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = "postgresql://orbit_user:orbit_password@db:5432/orbit_db"
    DATABASE_URL_LOCAL: str = "postgresql://orbit_user:orbit_password@localhost:5432/orbit_db"
    SQLITE_FALLBACK_URL: str = "sqlite:///./orbit_phase1.db"

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Demo Account Secrets (Configurable via ENV)
    DEMO_PASSWORD: str = "Password123!"

    class Config:
        case_sensitive = True
        env_file = ".env"
        extra = "allow"

settings = Settings()
