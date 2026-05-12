"""
SQLAlchemy async engine, session factory, and declarative Base.
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from backend.app.config import settings
import asyncio
import logging

engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncSession:
    """FastAPI dependency that yields an async DB session."""
    async with async_session() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    """Create all tables (dev convenience — use Alembic in production).

    Retries a few times while waiting for the database to become available
    so the FastAPI app doesn't exit immediately if MySQL is still starting.
    """
    logger = logging.getLogger(__name__)
    retries = 12
    delay = 2
    for attempt in range(1, retries + 1):
        try:
            async with engine.begin() as conn:
                await conn.run_sync(Base.metadata.create_all)
            return
        except Exception as exc:
            logger.warning("Database unavailable, attempt %d/%d: %s", attempt, retries, exc)
            if attempt == retries:
                logger.error("Database still unavailable after %d attempts", retries)
                raise
            await asyncio.sleep(delay)
