from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator
from .settings import settings
import asyncio
import logging

logger = logging.getLogger(__name__)

# Create async engine for FastAPI with proper configuration
async_engine = create_async_engine(
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),
    echo=settings.DEBUG,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=300,  # Recycle connections every 5 minutes
    connect_args={
        "server_settings": {
            "application_name": "abordworks_tracker",
        }
    }
)

# Create sync engine for Alembic migrations
sync_engine = create_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,
)

# Session makers
AsyncSessionLocal = async_sessionmaker(
    async_engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

SessionLocal = sessionmaker(
    autocommit=False, 
    autoflush=False, 
    bind=sync_engine
)

# Base class for models
Base = declarative_base()

# Dependency for getting async database session
async def get_async_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            logger.error(f"Database session error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()

# Improved health check function with better error handling
async def check_database_health() -> bool:
    """Check if database connection is healthy with detailed error logging"""
    try:
        logger.info("Checking database health...")
        
        # Method 1: Simple connection test
        async with async_engine.begin() as conn:
            result = await conn.execute(text("SELECT 1 as health_check"))
            row = result.fetchone()
            if row and row[0] == 1:
                logger.info("✅ Database health check passed")
                return True
            else:
                logger.error("❌ Database health check failed - unexpected result")
                return False
                
    except Exception as e:
        logger.error(f"❌ Database health check failed: {type(e).__name__}: {str(e)}")
        
        # Try alternative connection method
        try:
            logger.info("Trying alternative connection method...")
            async with AsyncSessionLocal() as session:
                result = await session.execute(text("SELECT 1"))
                row = result.fetchone()
                if row and row[0] == 1:
                    logger.info("✅ Alternative database connection successful")
                    return True
        except Exception as e2:
            logger.error(f"❌ Alternative connection also failed: {type(e2).__name__}: {str(e2)}")
        
        return False

# Sync version for troubleshooting
def check_database_health_sync() -> bool:
    """Synchronous database health check for debugging"""
    try:
        with sync_engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            row = result.fetchone()
            return row is not None and row[0] == 1
    except Exception as e:
        print(f"Sync health check failed: {e}")
        return False