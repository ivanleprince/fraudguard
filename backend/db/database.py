from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from core.config import settings

_sqlite = settings.DATABASE_URL.startswith("sqlite")

if _sqlite:
    _db_path = Path(__file__).resolve().parent.parent / "fraudguard_app.db"
    _db_url = f"sqlite:///{_db_path}"
else:
    _db_url = settings.DATABASE_URL

db_url = _db_url  # exported so other modules (admin panel, alembic) use the same resolved URL

engine = create_engine(
    _db_url,
    connect_args={"check_same_thread": False} if _sqlite else {},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_health() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(__import__("sqlalchemy").text("SELECT 1"))
        return True
    except Exception:
        return False
