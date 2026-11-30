import logging
from collections.abc import Iterator

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import DATABASE_URL

logger = logging.getLogger(__name__)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    db: Session | None = None
    try:
        db = SessionLocal()
        yield db
    except SQLAlchemyError as exc:
        if db is not None:
            db.rollback()
        logger.exception("Database operation failed")
        raise HTTPException(
            status_code=503,
            detail="Database temporarily unavailable",
        ) from exc
    finally:
        if db is not None:
            db.close()

