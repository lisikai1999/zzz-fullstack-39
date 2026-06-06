import pytest
import time
import asyncio

from rate_limiting.fixed_window import FixedWindowLimiter
from rate_limiting.sliding_window_log import SlidingWindowLogLimiter
from rate_limiting.sliding_window_counter import SlidingWindowCounterLimiter
from rate_limiting.leaky_bucket import LeakyBucketLimiter
from rate_limiting.token_bucket import TokenBucketLimiter


@pytest.mark.asyncio
async def test_fixed_window(redis_client):
    limiter = FixedWindowLimiter(redis_client, max_requests=5, window_seconds=10)
    await limiter.init()

    for i in range(5):
        allowed, remaining = await limiter.is_allowed("route1", "client1")
        assert allowed is True

    allowed, remaining = await limiter.is_allowed("route1", "client1")
    assert allowed is False


@pytest.mark.asyncio
async def test_sliding_window_log(redis_client):
    limiter = SlidingWindowLogLimiter(redis_client, max_requests=3, window_seconds=10)
    await limiter.init()

    for i in range(3):
        allowed, _ = await limiter.is_allowed("route1", "client1")
        assert allowed is True

    allowed, _ = await limiter.is_allowed("route1", "client1")
    assert allowed is False


@pytest.mark.asyncio
async def test_sliding_window_counter(redis_client):
    limiter = SlidingWindowCounterLimiter(redis_client, max_requests=5, window_seconds=10)
    await limiter.init()

    for i in range(5):
        allowed, _ = await limiter.is_allowed("route1", "client1")
        assert allowed is True

    allowed, _ = await limiter.is_allowed("route1", "client1")
    assert allowed is False


@pytest.mark.asyncio
async def test_leaky_bucket(redis_client):
    limiter = LeakyBucketLimiter(redis_client, capacity=3, leak_rate=1.0)
    await limiter.init()

    for i in range(3):
        allowed, _ = await limiter.is_allowed("route1", "client1")
        assert allowed is True

    allowed, _ = await limiter.is_allowed("route1", "client1")
    assert allowed is False


@pytest.mark.asyncio
async def test_token_bucket(redis_client):
    limiter = TokenBucketLimiter(redis_client, capacity=5, refill_rate=1.0)
    await limiter.init()

    for i in range(5):
        allowed, _ = await limiter.is_allowed("route1", "client1")
        assert allowed is True

    allowed, _ = await limiter.is_allowed("route1", "client1")
    assert allowed is False


@pytest.mark.asyncio
async def test_token_bucket_refill(redis_client):
    limiter = TokenBucketLimiter(redis_client, capacity=2, refill_rate=10.0)
    await limiter.init()

    for i in range(2):
        allowed, _ = await limiter.is_allowed("route1", "client2")
        assert allowed is True

    allowed, _ = await limiter.is_allowed("route1", "client2")
    assert allowed is False

    await asyncio.sleep(0.2)
    allowed, _ = await limiter.is_allowed("route1", "client2")
    assert allowed is True
