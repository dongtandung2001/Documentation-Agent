"""Redis-backed rate limiting middleware"""
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import redis.asyncio as aioredis
from typing import Optional
import time

from ..config import settings
from ..utils.logger import logger


class RateLimiterMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using Redis"""

    def __init__(self, app):
        super().__init__(app)
        self.redis_client: Optional[aioredis.Redis] = None

    async def init_redis(self):
        """Initialize Redis connection"""
        if self.redis_client is None:
            try:
                self.redis_client = await aioredis.from_url(
                    f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}",
                    password=settings.REDIS_PASSWORD,
                    encoding="utf-8",
                    decode_responses=True
                )
                logger.info("Redis client initialized for rate limiting")
            except Exception as e:
                logger.error(f"Failed to connect to Redis: {e}")
                # Continue without rate limiting if Redis is unavailable
                pass

    async def dispatch(self, request: Request, call_next):
        # Initialize Redis if not already done
        if self.redis_client is None:
            await self.init_redis()

        # Skip rate limiting if Redis is unavailable
        if self.redis_client is None:
            logger.warning("Rate limiting disabled - Redis unavailable")
            return await call_next(request)

        # Get client identifier (user_id or IP)
        client_id = self._get_client_identifier(request)

        # Check rate limit
        is_allowed, retry_after = await self._check_rate_limit(client_id)

        if not is_allowed:
            logger.warning(
                f"Rate limit exceeded for client: {client_id}",
                path=request.url.path
            )
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": "Rate limit exceeded",
                    "retry_after": retry_after
                },
                headers={"Retry-After": str(retry_after)}
            )

        return await call_next(request)

    def _get_client_identifier(self, request: Request) -> str:
        """Get unique client identifier for rate limiting"""
        # Use user_id if authenticated
        if hasattr(request.state, "user_id") and request.state.user_id:
            return f"user:{request.state.user_id}"

        # Fall back to IP address
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()
        else:
            client_ip = request.client.host

        return f"ip:{client_ip}"

    async def _check_rate_limit(self, client_id: str) -> tuple[bool, int]:
        """
        Check if client has exceeded rate limit using token bucket algorithm
        Returns (is_allowed, retry_after_seconds)
        """
        key = f"rate_limit:{client_id}"
        current_time = int(time.time())

        try:
            # Get current bucket state
            pipe = self.redis_client.pipeline()
            pipe.hgetall(key)
            result = await pipe.execute()
            bucket = result[0]

            if not bucket:
                # First request - initialize bucket
                tokens = settings.RATE_LIMIT_PER_MINUTE - 1
                await self.redis_client.hset(
                    key,
                    mapping={
                        "tokens": tokens,
                        "last_refill": current_time
                    }
                )
                await self.redis_client.expire(key, 60)
                return True, 0

            # Calculate token refill
            tokens = float(bucket.get("tokens", 0))
            last_refill = int(bucket.get("last_refill", current_time))
            time_passed = current_time - last_refill

            # Refill tokens (1 token per second up to max)
            refill_amount = time_passed * (settings.RATE_LIMIT_PER_MINUTE / 60)
            tokens = min(settings.RATE_LIMIT_PER_MINUTE, tokens + refill_amount)

            if tokens >= 1:
                # Allow request and consume token
                tokens -= 1
                await self.redis_client.hset(
                    key,
                    mapping={
                        "tokens": tokens,
                        "last_refill": current_time
                    }
                )
                await self.redis_client.expire(key, 60)
                return True, 0
            else:
                # Rate limit exceeded
                retry_after = int((1 - tokens) * 60 / settings.RATE_LIMIT_PER_MINUTE)
                return False, retry_after

        except Exception as e:
            logger.error(f"Rate limit check failed: {e}")
            # Allow request on error to prevent service disruption
            return True, 0


class RateLimiter:
    """Standalone rate limiter for programmatic use"""

    @staticmethod
    async def check_limit(
        client_id: str,
        limit: int = None,
        window: int = 60
    ) -> bool:
        """Check if client has exceeded custom rate limit"""
        # Implementation similar to middleware
        pass
