from app import models  # noqa: F401 - registers model metadata
from app.database.base import Base
from app.database.session import engine


def create_tables() -> None:
    # Convenience bootstrap for local development.
    # Use Alembic migrations for controlled deployments.
    Base.metadata.create_all(bind=engine)
