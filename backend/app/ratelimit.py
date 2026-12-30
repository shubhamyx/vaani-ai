import logging
import time
from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request, status
from redis.exceptions import RedisError
from starlette.requests import HTTPConnection

from app.redis_client import redis_client

log = logging.getLogger("vaani.ratelimit")


@dataclass(frozen=True)
class Limit:
    times: int    # allowed hits...
    seconds: int  # ...per window of this length


def client_ip(conn: HTTPConnection) -> str:
    """The visitor's IP. Behind nginx, request.client is nginx itself, so we read
    the X-Real-IP header nginx sets. (Only trust it because the backend is reached
    through nginx; on the server we'll close port 8000 to the outside, step 4.6.)"""
    return conn.headers.get("x-real-ip") or (conn.client.host if conn.client else "unknown")


def _window(limit: Limit) -> tuple[int, float]:
    """Current window number, and when it ends."""
    now = time.time()
    window = int(now // limit.seconds)
    return window, (window + 1) * limit.seconds


class RedisRateLimiter:
    """
    Fixed-window counter in Redis: one key per (who, limit, window).
    INCR is atomic, so concurrent requests and multiple backend processes
    all count correctly. Keys expire by themselves when their window ends.
    """

    async def hit(self, key: str, limit: Limit) -> int:
        """Counts one hit. Returns 0 if allowed, else the seconds until the window resets."""
        window, ends_at = _window(limit)
        k = f"rl:{key}:{limit.times}/{limit.seconds}:{window}"
        try:
            async with redis_client.pipeline(transaction=True) as pipe:
                pipe.incr(k)
                pipe.expire(k, limit.seconds + 1, nx=True)  # set the TTL only on the first hit
                count, _ = await pipe.execute()
        except RedisError as e:
            # Fail open: better to briefly lose rate limiting than to lock everyone out.
            log.warning("rate limiter unavailable, allowing request",
                        extra={"fields": {"error": repr(e)}})
            return 0

        if count > limit.times:
            return max(1, int(ends_at - time.time()))
        return 0


class MemoryRateLimiter:
    """Same idea in this process's memory. Used when REDIS_URL is empty (tests, quick local runs)."""

    def __init__(self) -> None:
        self._counts: dict[str, int] = {}
        self._expires: dict[str, float] = {}
        self._last_purge = time.time()

    async def hit(self, key: str, limit: Limit) -> int:
        window, ends_at = _window(limit)
        k = f"{key}|{limit.times}/{limit.seconds}|{window}"
        count = self._counts.get(k, 0) + 1
        self._counts[k] = count
        self._expires[k] = ends_at

        now = time.time()
        if now - self._last_purge > 60:  # drop finished windows once a minute
            for old in [x for x, exp in self._expires.items() if exp <= now]:
                self._counts.pop(old, None)
                self._expires.pop(old, None)
            self._last_purge = now

        if count > limit.times:
            return max(1, int(ends_at - now))
        return 0


limiter = RedisRateLimiter() if redis_client is not None else MemoryRateLimiter()


async def enforce(key: str, limit: Limit) -> None:
    """Raise 429 if `key` is over `limit`. Use inside an endpoint when the key needs the body or the user."""
    retry = await limiter.hit(key, limit)
    if retry:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"Too many requests. Try again in {retry} s.",
            headers={"Retry-After": str(retry)},
        )


def limit_by_ip(name: str, limit: Limit):
    """Use as a route dependency: @router.post(..., dependencies=[limit_by_ip("signup", Limit(5, 3600))])"""

    async def dependency(request: Request) -> None:
        await enforce(f"{name}:{client_ip(request)}", limit)

    return Depends(dependency)