"""SQLModel database engine and session dependency injection.

Follows Pattern 2 (Session Dependency Injection) from 03-RESEARCH.md.
"""

from typing import Annotated

from fastapi import Depends
from sqlmodel import Session, create_engine, select

from src.api.config import get_settings

# Create SQLite engine with thread safety configuration
# check_same_thread=False required for FastAPI threadpool (Pitfall 1 mitigation)
settings = get_settings()
connect_args = {"check_same_thread": False}
engine = create_engine(settings.database_url, connect_args=connect_args)


def get_session():
    """Provide database session for request.

    Yields:
        Session: SQLModel database session (automatically cleaned up after request)
    """
    with Session(engine) as session:
        yield session


# Type alias for cleaner endpoint signatures
SessionDep = Annotated[Session, Depends(get_session)]


def is_database_empty() -> bool:
    """Check if database has any query logs.

    Returns:
        bool: True if database is empty, False if it contains queries
    """
    with Session(engine) as session:
        # Import here to avoid circular dependency
        from src.api.models import QueryLog

        return session.exec(select(QueryLog)).first() is None
