import redis.asyncio as redis
from app import config

redis_client: redis.Redis | None = (
    redis.from_url(
        config.REDIS_URL,
        decode_responses=True,
        socket_timeout=1,
        socket_connect_timeout=1,
    )
    if config.REDIS_URL
    else None
)

