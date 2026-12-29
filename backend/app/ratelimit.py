import time
from dataclasses import dataclass

from fastapi import Depends, HTTPException, Request, status
from starlette.requests import HTTPConnection


@dataclass(frozen=True)
class Limit:
    times: int    # allowed hits...
    seconds: int  # ...per window of this length


def client_ip(conn: HTTPConnection) -> str:
    """The visitor's IP. Behind nginx, request.client is nginx itself, so we read
    the X-Real-IP header nginx sets. (Only trust it because the backend is reached
    through nginx; on the server we'll close port 8000 to the outside, step 4.6.)"""
    return conn.headers.get("x-real-ip") or (conn.client.host if conn.client else "unknown")


class MemoryRateLimiter:
    """
    Fixed-window counter: at most `times` hits per key in each `seconds`-long window.
    Kept in this process's memory, so it resets on restart and isn't shared between
    servers. Step 4.4 replaces it with Redis behind the same hit() method.
    """

    def __init__(self) -> None:
        self._counts: dict[str, int] = {}
        self._expires: dict[str, float] = {}
        self._last_purge = time.time()

    async def hit(self, key: str, limit: Limit) -> int:
        """Counts one hit. Returns 0 if allowed, else the seconds until the window resets."""
        now = time.time()
        window = int(now // limit.seconds)
        k = f"{key}|{limit.times}/{limit.seconds}|{window}"

        count = self._counts.get(k, 0) + 1
        self._counts[k] = count
        self._expires[k] = (window + 1) * limit.seconds

        if now - self._last_purge > 60:  # drop finished windows once a minute
            self._purge(now)

        if count > limit.times:
            return max(1, int(self._expires[k] - now))
        return 0

    def _purge(self, now: float) -> None:
        for k in [k for k, exp in self._expires.items() if exp <= now]:
            self._counts.pop(k, None)
            self._expires.pop(k, None)
        self._last_purge = now


limiter = MemoryRateLimiter()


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

    