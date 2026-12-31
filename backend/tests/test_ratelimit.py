from app.ratelimit import Limit, MemoryRateLimiter


async def test_blocks_after_the_limit():
    limiter = MemoryRateLimiter()
    limit = Limit(3, 60)
    results = [await limiter.hit("k", limit) for _ in range(4)]
    assert results[:3] == [0, 0, 0]  # allowed
    assert results[3] > 0            # blocked, with seconds to wait


async def test_keys_are_counted_separately():
    limiter = MemoryRateLimiter()
    limit = Limit(1, 60)
    assert await limiter.hit("a", limit) == 0
    assert await limiter.hit("b", limit) == 0  # a different key has its own count
    assert await limiter.hit("a", limit) > 0