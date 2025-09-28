from contextlib import asynccontextmanager
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings

# Convert sync URL to async URL if needed
# psycopg async driver uses 'postgresql+psycopg' (works for both sync/async in v3),
# but SQLAlchemy async requires 'postgresql+psycopg' WITH AsyncEngine. We'll use it directly.
engine = create_async_engine(settings.database_url, echo=False, future=True)

async_session = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)

class Base(DeclarativeBase):
    pass

@asynccontextmanager
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    session = async_session()
    try:
        yield session
        await session.commit()
    except:  # noqa
        await session.rollback()
        raise
    finally:
        await session.close()