"""
Redis Client Configuration
Manages Redis connections, provides connection pool, and handles errors gracefully.
"""

import redis.asyncio as redis
from redis.asyncio import Redis
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# Global Redis connection pool
redis_client: Redis | None = None


async def init_redis():
    """Initialize Redis connection pool"""
    global redis_client
    try:
        redis_client = redis.from_url(
            f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
            password=settings.REDIS_PASSWORD,
            encoding="utf-8",
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True
        )
        # Test connection
        await redis_client.ping()
        logger.info("Redis connection established successfully")
    except Exception as e:
        logger.warning(f"Failed to connect to Redis: {e}. Rate limiting may not work.")
        redis_client = None


async def close_redis():
    """Close Redis connection pool"""
    global redis_client
    if redis_client:
        try:
            await redis_client.close()
            logger.info("Redis connection closed")
        except Exception as e:
            logger.error(f"Error closing Redis connection: {e}")
        finally:
            redis_client = None


def get_redis() -> Redis | None:
    """Get Redis client instance"""
    return redis_client

