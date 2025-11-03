"""
Rate Limiting Service
Implements Redis-based rate limiting using sliding window algorithm.
"""

from datetime import datetime, timedelta
import logging
from typing import Optional
from app.redis_client import get_redis
from app.config import settings

logger = logging.getLogger(__name__)


class RateLimitService:
    """Service for managing rate limits using Redis"""
    
    def __init__(self):
        self.max_requests = settings.RATE_LIMIT_MAX_REQUESTS
        self.window_seconds = settings.RATE_LIMIT_WINDOW_SECONDS
    
    async def check_rate_limit(self, identifier: str) -> tuple[bool, Optional[int]]:
        """
        Check if identifier has exceeded rate limit.
        
        Args:
            identifier: Unique identifier (e.g., IP address)
        
        Returns:
            Tuple of (is_allowed, retry_after_seconds)
            - is_allowed: True if request is allowed, False if rate limited
            - retry_after_seconds: Seconds to wait before retry (None if allowed)
        """
        redis_client = get_redis()
        
        if not redis_client:
            # If Redis is unavailable, allow request (fail-open)
            logger.warning("Redis unavailable, allowing request without rate limiting")
            return True, None
        
        try:
            key = f"rate_limit:{identifier}:votes"
            now = datetime.now()
            window_start = now - timedelta(seconds=self.window_seconds)
            
            # Create pipeline for atomic operations
            pipeline = redis_client.pipeline()
            
            # Remove old entries (outside window)
            pipeline.zremrangebyscore(key, 0, window_start.timestamp())
            
            # Count current entries in window (before adding new one)
            pipeline.zcard(key)
            
            # Execute pipeline to get current count
            results = await pipeline.execute()
            current_count = results[1]
            
            # Check if adding this request would exceed limit
            if current_count >= self.max_requests:
                # Calculate retry after
                oldest_timestamp = await redis_client.zrange(key, 0, 0, withscores=True)
                if oldest_timestamp:
                    oldest_time = datetime.fromtimestamp(oldest_timestamp[0][1])
                    retry_after = int((oldest_time + timedelta(seconds=self.window_seconds) - now).total_seconds())
                    retry_after = max(1, retry_after)  # At least 1 second
                else:
                    retry_after = self.window_seconds
                
                logger.warning(f"Rate limit exceeded for {identifier}: {current_count}/{self.max_requests}")
                return False, retry_after
            
            # Add current request (if allowed)
            pipeline = redis_client.pipeline()
            pipeline.zadd(key, {str(now.timestamp()): now.timestamp()})
            pipeline.expire(key, self.window_seconds)
            await pipeline.execute()
            
            logger.debug(f"Rate limit check passed for {identifier}: {current_count + 1}/{self.max_requests}")
            return True, None
            
        except Exception as e:
            # On error, allow request (fail-open)
            logger.error(f"Error checking rate limit: {e}")
            return True, None
    
    async def get_remaining_requests(self, identifier: str) -> int:
        """
        Get remaining requests for identifier.
        
        Args:
            identifier: Unique identifier (e.g., IP address)
        
        Returns:
            Number of remaining requests in current window
        """
        redis_client = get_redis()
        
        if not redis_client:
            return self.max_requests
        
        try:
            key = f"rate_limit:{identifier}:votes"
            now = datetime.now()
            window_start = now - timedelta(seconds=self.window_seconds)
            
            # Remove old entries
            await redis_client.zremrangebyscore(key, 0, window_start.timestamp())
            
            # Get current count
            count = await redis_client.zcard(key)
            remaining = max(0, self.max_requests - count)
            
            return remaining
        except Exception as e:
            logger.error(f"Error getting remaining requests: {e}")
            return self.max_requests

