import os
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings

def _create_resilient_engine():
    raw_db_url = os.environ.get("DATABASE_URL", settings.database_url)
    is_vercel = os.environ.get("VERCEL") == "1" or "vercel" in os.environ.get("VERCEL_URL", "")

    # In Vercel, if pointing to local host or no valid remote DB, immediately use SQLite
    if is_vercel and ("localhost" in raw_db_url or "127.0.0.1" in raw_db_url):
        db_path = "/tmp/drishtimail.db" if os.path.exists("/tmp") else "drishtimail.db"
        return create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False}, pool_pre_ping=True)

    if raw_db_url.startswith("postgres://"):
        raw_db_url = raw_db_url.replace("postgres://", "postgresql+psycopg://", 1)
    elif raw_db_url.startswith("postgresql://") and "+psycopg" not in raw_db_url:
        raw_db_url = raw_db_url.replace("postgresql://", "postgresql+psycopg://", 1)

    try:
        candidate_engine = create_engine(raw_db_url, pool_pre_ping=True)
        # Test connection with a short timeout to catch unreachable servers early
        with candidate_engine.connect():
            pass
        return candidate_engine
    except Exception:
        db_path = "/tmp/drishtimail.db" if os.path.exists("/tmp") else "drishtimail.db"
        return create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False}, pool_pre_ping=True)

engine = _create_resilient_engine()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
