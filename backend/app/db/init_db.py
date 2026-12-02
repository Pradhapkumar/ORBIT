from backend.app.db.base import Base
from backend.app.db.session import engine
from backend.app.models import *  # Ensure all models are imported so Base.metadata is populated
from backend.app.core.logging import logger

def init_db():
    """Create all database tables."""
    logger.info("Initializing database schema...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database schema initialized successfully.")

def reset_db():
    """Drop and recreate all database tables."""
    logger.warning("Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    logger.info("Database reset complete.")
