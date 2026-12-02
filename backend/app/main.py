import os
import sys
from pathlib import Path

# Ensure root workspace and backend dir are in sys.path
_current_dir = Path(__file__).resolve().parent
_backend_dir = _current_dir.parent
_workspace_dir = _backend_dir.parent
for p in [str(_workspace_dir), str(_backend_dir)]:
    if p not in sys.path:
        sys.path.insert(0, p)

from contextlib import asynccontextmanager
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from backend.app.core.config import settings
from backend.app.core.logging import setup_logging, logger
from backend.app.core.middleware import setup_middleware
from backend.app.db.init_db import init_db
from backend.app.db.session import engine
from backend.app.api.v1.api import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup lifecycle
    setup_logging()
    logger.info(f"Starting {settings.PROJECT_NAME} in [{settings.ENV}] mode...")
    init_db()
    yield
    # Shutdown lifecycle
    logger.info("Shutting down application...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Setup security headers & request tracking
setup_middleware(app)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health & Readiness Endpoints
@app.get("/health", tags=["Observability"], status_code=status.HTTP_200_OK)
def health_check():
    """Liveness probe returning application runtime status."""
    return {
        "status": "healthy",
        "service": "orbit-backend",
        "version": settings.VERSION,
        "environment": settings.ENV
    }

@app.get("/ready", tags=["Observability"], status_code=status.HTTP_200_OK)
def readiness_check():
    """Readiness probe verifying active database connection."""
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {
            "status": "ready",
            "database": "connected"
        }
    except Exception as e:
        logger.error(f"Database readiness check failed: {e}")
        return {
            "status": "not_ready",
            "database": "disconnected",
            "error": str(e)
        }

# Mount v1 Router
app.include_router(api_router, prefix=settings.API_V1_STR)
