from sqlmodel import SQLModel, Session, create_engine, text

import app.model  # noqa: F401 — register all models with SQLModel metadata
from app.core.config import settings
from app.core.logger import get_logger

logger = get_logger(__name__)

engine = create_engine(settings.database_url, echo=settings.debug)


def create_db_and_tables():
    logger.info("Creating database tables", url=settings.database_url)
    SQLModel.metadata.create_all(engine)
    _run_migrations()
    logger.info("Database tables ready")


def _run_migrations():
    try:
        with engine.connect() as conn:
            conn.execute(text("""
                DO $$
                BEGIN
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'conversations' AND column_name = 'session_id'
                    ) THEN
                        ALTER TABLE conversations ADD COLUMN session_id VARCHAR(64) NOT NULL DEFAULT '';
                        CREATE INDEX IF NOT EXISTS ix_conversations_session_id ON conversations (session_id);
                    END IF;
                END $$;
            """))
            conn.commit()
            logger.info("Migration: session_id column added to conversations")
    except Exception:
        logger.warning("Migration check skipped (table may not exist yet)")

    try:
        with engine.connect() as conn:
            conn.execute(text("""
                DO $$
                BEGIN
                    IF EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'inference_logs' AND column_name = 'session_id'
                    ) AND NOT EXISTS (
                        SELECT 1 FROM information_schema.columns
                        WHERE table_name = 'inference_logs' AND column_name = 'correlation_id'
                    ) THEN
                        ALTER TABLE inference_logs RENAME COLUMN session_id TO correlation_id;
                    END IF;
                END $$;
            """))
            conn.commit()
            logger.info("Migration: session_id renamed to correlation_id in inference_logs")
    except Exception:
        logger.warning("Migration check for inference_logs skipped")
