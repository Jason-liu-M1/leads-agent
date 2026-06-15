"""Database connection and session management."""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """SQLAlchemy declarative base class."""
    pass


def get_db():
    """FastAPI dependency that yields a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables in the database.

    Import all models here so that Base.metadata knows about them
    before calling create_all.
    """
    # Import all models so they register with Base.metadata
    import app.models.lead  # noqa: F401
    import app.models.company  # noqa: F401
    import app.models.email_draft  # noqa: F401
    import app.models.follow_up  # noqa: F401
    import app.models.notification  # noqa: F401
    import app.models.product_profile  # noqa: F401

    Base.metadata.create_all(bind=engine)
