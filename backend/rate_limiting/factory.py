import redis.asyncio as aioredis
from models.route import RateLimitRule, RateLimitAlgorithm
from rate_limiting.base import RateLimiter
from rate_limiting.fixed_window import FixedWindowLimiter
from rate_limiting.sliding_window_log import SlidingWindowLogLimiter
from rate_limiting.sliding_window_counter import SlidingWindowCounterLimiter
from rate_limiting.leaky_bucket import LeakyBucketLimiter
from rate_limiting.token_bucket import TokenBucketLimiter


_limiter_cache: dict[str, RateLimiter] = {}


async def get_rate_limiter(rule: RateLimitRule, redis: aioredis.Redis) -> RateLimiter:
    cache_key = f"{rule.algorithm}:{rule.requests_per_window}:{rule.window_seconds}:{rule.burst_size}:{rule.refill_rate}"
    if cache_key in _limiter_cache:
        return _limiter_cache[cache_key]

    limiter: RateLimiter

    if rule.algorithm == RateLimitAlgorithm.FIXED_WINDOW:
        limiter = FixedWindowLimiter(redis, rule.requests_per_window, rule.window_seconds)
    elif rule.algorithm == RateLimitAlgorithm.SLIDING_WINDOW_LOG:
        limiter = SlidingWindowLogLimiter(redis, rule.requests_per_window, rule.window_seconds)
    elif rule.algorithm == RateLimitAlgorithm.SLIDING_WINDOW_COUNTER:
        limiter = SlidingWindowCounterLimiter(redis, rule.requests_per_window, rule.window_seconds)
    elif rule.algorithm == RateLimitAlgorithm.LEAKY_BUCKET:
        capacity = rule.burst_size or rule.requests_per_window
        leak_rate = rule.refill_rate or (rule.requests_per_window / rule.window_seconds)
        limiter = LeakyBucketLimiter(redis, capacity, leak_rate)
    elif rule.algorithm == RateLimitAlgorithm.TOKEN_BUCKET:
        capacity = rule.burst_size or rule.requests_per_window
        refill_rate = rule.refill_rate or (rule.requests_per_window / rule.window_seconds)
        limiter = TokenBucketLimiter(redis, capacity, refill_rate)
    else:
        raise ValueError(f"Unknown algorithm: {rule.algorithm}")

    await limiter.init()
    _limiter_cache[cache_key] = limiter
    return limiter
