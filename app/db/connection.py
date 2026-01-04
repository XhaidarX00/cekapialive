import asyncpg
import asyncio
from yoyo import read_migrations, get_backend
from contextlib import asynccontextmanager
from typing import Optional
import logging
from app.core.config import app_config

logger = logging.getLogger(__name__)


class DatabaseClient:
    """Database client singleton wrapper"""
    _instance: Optional['DatabaseClient'] = None
    _pool: Optional[asyncpg.Pool] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    async def init(self):
        """Initialize database connection pool"""
        if self._pool is None:
            self._pool = await asyncpg.create_pool(
                dsn=app_config.database.url,
                min_size=app_config.database.min_size,
                max_size=app_config.database.max_size,
                command_timeout=app_config.database.command_timeout,
                statement_cache_size=0
            )
            # Test connection
            async with self._pool.acquire() as conn:
                await conn.execute("SELECT 1;")
            logger.info("✅ Database pool initialized")
        return self._pool
    
    async def close(self):
        """Close database connection pool"""
        if self._pool:
            await self._pool.close()
            self._pool = None
            logger.info("🧹 Database pool closed")
        else:
            logger.warning("Database pool not initialized")
    
    @property
    def pool(self) -> asyncpg.Pool:
        """Get database pool instance"""
        if self._pool is None:
            raise ValueError("Database pool not initialized. Call init() first.")
        return self._pool
    
    def is_initialized(self) -> bool:
        """Check if database pool is initialized"""
        return self._pool is not None


# Global instance
db_client = DatabaseClient()


async def init_database():
    """Initialize database connection pool on startup"""
    return await db_client.init()


async def close_database():
    """Close database connection pool on shutdown"""
    await db_client.close()


@asynccontextmanager
async def get_connection():
    """Get a single connection from pool"""
    if not db_client.is_initialized():
        raise RuntimeError("Database pool not initialized. Call init_database() first.")
    
    conn = await db_client.pool.acquire()
    try:
        yield conn
    finally:
        await db_client.pool.release(conn)


@asynccontextmanager
async def transactional_query(retries: int = 3):
    """Transactional query with automatic retry on deadlock"""
    async with get_connection() as conn:
        backoff = 0.1
        
        for attempt in range(retries):
            tx = conn.transaction()
            await tx.start()
            
            try:
                yield conn
                await tx.commit()
                return
                
            except Exception as e:
                await tx.rollback()
                
                msg = str(e).lower()
                is_deadlock = "deadlock" in msg or "serialization" in msg
                has_retries_left = attempt < retries - 1
                
                if is_deadlock and has_retries_left:
                    logger.warning(f"Deadlock detected, retrying... (attempt {attempt + 1}/{retries})")
                    await asyncio.sleep(backoff)
                    backoff *= 2
                    continue
                
                logger.error(f"Transaction failed: {e}")
                raise


def run_yoyo_migrations():
    """Run yoyo migrations"""
    try:
        backend = get_backend(app_config.database.url)
        migrations = read_migrations('./migrations')
        migrations_to_apply = backend.to_apply(migrations)
        if migrations_to_apply:
            backend.apply_migrations(migrations_to_apply)
            logger.info("✅ Migrations applied successfully")
        else:
            logger.info("No new migrations to apply")
    except Exception as e:
        logger.error(f"Migration error: {e}")
        raise


def get_database_pool() -> asyncpg.Pool:
    """Get database pool"""
    return db_client.pool
