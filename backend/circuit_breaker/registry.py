"""
Circuit breaker instance cache with config-aware invalidation.
Extracted to avoid circular imports between gateway and routes modules.
"""
from typing import Optional

import redis.asyncio as aioredis

from models.route import RouteConfig, CircuitBreakerRule
from models.circuit_breaker import CircuitBreakerConfig
from circuit_breaker.state_machine import CircuitBreaker


# CB cache: keyed by route_id, stores (config_hash, CircuitBreaker)
_cache: dict[str, tuple[str, CircuitBreaker]] = {}


def _config_hash(rule: Optional[CircuitBreakerRule]) -> str:
    if rule is None:
        return "default"
    return (
        f"{rule.failure_rate_threshold}:{rule.slow_call_rate_threshold}:"
        f"{rule.slow_call_duration_seconds}:{rule.window_size}:"
        f"{rule.wait_duration_open_seconds}:{rule.permitted_calls_half_open}"
    )


def invalidate(route_id: str):
    """Evict a cached CB instance when route config changes or route is deleted."""
    _cache.pop(route_id, None)


async def get_or_create(route: RouteConfig, redis: aioredis.Redis) -> CircuitBreaker:
    """
    Get or create a circuit breaker for this route.
    Each route has its own CB keyed by route_id, even if upstream_url overlaps
    with another route (different routes may have different thresholds).
    Invalidates automatically when config hash diverges.
    """
    route_id = route.id or route.upstream_url
    config_hash = _config_hash(route.circuit_breaker)

    cached = _cache.get(route_id)
    if cached is not None:
        cached_hash, cb = cached
        if cached_hash == config_hash:
            return cb

    if route.circuit_breaker:
        r = route.circuit_breaker
        config = CircuitBreakerConfig(
            failure_rate_threshold=r.failure_rate_threshold,
            slow_call_rate_threshold=r.slow_call_rate_threshold,
            slow_call_duration_seconds=r.slow_call_duration_seconds,
            window_size=r.window_size,
            wait_duration_open_seconds=r.wait_duration_open_seconds,
            permitted_calls_half_open=r.permitted_calls_half_open,
        )
    else:
        config = CircuitBreakerConfig()

    service_id = f"{route.upstream_url}##{route_id}"
    cb = CircuitBreaker(service_id, config, redis)
    _cache[route_id] = (config_hash, cb)
    return cb
