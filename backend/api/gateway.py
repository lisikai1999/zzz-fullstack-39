import time
import json
from typing import Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from core.redis import get_redis
from models.route import RouteConfig, CircuitBreakerRule
from models.tenant import Tenant
from models.circuit_breaker import CircuitBreakerConfig
from proxy.forwarder import RequestForwarder
from proxy.upstream_registry import UpstreamRegistry
from rate_limiting.factory import get_rate_limiter
from circuit_breaker.state_machine import CircuitBreaker
from circuit_breaker.registry import get_or_create as get_circuit_breaker, invalidate as invalidate_circuit_breaker
from quota.manager import QuotaManager
from quota.scheduler import WeightedFairScheduler
from quota.fallback import FallbackResponder
from monitoring.collector import MetricsCollector

router = APIRouter()

# --- Singleton objects reused across all requests ---
_forwarder: Optional[RequestForwarder] = None
_registry: Optional[UpstreamRegistry] = None
_quota_manager: Optional[QuotaManager] = None
_scheduler: Optional[WeightedFairScheduler] = None
_collector: Optional[MetricsCollector] = None
_fallback: FallbackResponder = FallbackResponder()


async def _get_forwarder() -> RequestForwarder:
    global _forwarder
    if _forwarder is None:
        _forwarder = RequestForwarder()
    return _forwarder


async def _get_registry() -> UpstreamRegistry:
    global _registry
    r = await get_redis()
    if _registry is None:
        _registry = UpstreamRegistry(r)
    await _registry.refresh_if_needed()
    return _registry


async def _get_quota_manager() -> QuotaManager:
    global _quota_manager
    if _quota_manager is None:
        r = await get_redis()
        _quota_manager = QuotaManager(r)
        await _quota_manager.init()
    return _quota_manager


async def _get_scheduler() -> WeightedFairScheduler:
    global _scheduler
    if _scheduler is None:
        r = await get_redis()
        _scheduler = WeightedFairScheduler(r)
    return _scheduler


async def _get_collector() -> MetricsCollector:
    global _collector
    if _collector is None:
        r = await get_redis()
        _collector = MetricsCollector(r)
    return _collector


@router.api_route("/gw/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"])
async def gateway_proxy(request: Request, path: str):
    start_time = time.time()
    r = await get_redis()
    collector = await _get_collector()
    scheduler = await _get_scheduler()

    # 1. Resolve tenant from API key
    api_key = request.headers.get("x-api-key")
    tenant: Optional[Tenant] = None
    if api_key:
        tenant_data = await r.get(f"tenant:key:{api_key}")
        if tenant_data:
            tenant = Tenant(**json.loads(tenant_data))

    # 2. Match route (in-memory trie, refreshes only on version change)
    registry = await _get_registry()
    full_path = f"/{path}"
    route = registry.match_route(full_path, request.method)

    if not route:
        return JSONResponse(status_code=404, content={"error": "No route matched"})

    # 3. Check tenant quota
    if tenant:
        quota_manager = await _get_quota_manager()
        allowed, reason = await quota_manager.check_and_consume(tenant)
        if not allowed:
            await collector.record_rejection(route.id or "", tenant.id or "", "quota")
            return await _fallback.get_fallback_response(tenant, reason)

    # 4. Check rate limit
    if route.rate_limit:
        client_id = tenant.id if tenant else (request.client.host if request.client else "unknown")
        limiter = await get_rate_limiter(route.rate_limit, r)
        allowed, remaining = await limiter.is_allowed(route.id or "", client_id)
        if not allowed:
            await collector.record_rejection(route.id or "", tenant.id if tenant else "", "rate_limit")
            if tenant:
                return await _fallback.get_fallback_response(tenant, "rate_limited")
            return JSONResponse(
                status_code=429,
                content={"error": "rate_limited"},
                headers={"Retry-After": str(route.rate_limit.window_seconds)},
            )

    # 5. Weighted fair scheduling under overload (concurrency-based)
    if tenant:
        if not await scheduler.should_admit(tenant):
            await collector.record_rejection(route.id or "", tenant.id or "", "overload")
            return await _fallback.get_fallback_response(tenant, "overload")

    # 6. Check circuit breaker (per-route config)
    cb: Optional[CircuitBreaker] = None
    if route.circuit_breaker_enabled:
        cb = await get_circuit_breaker(route, r)
        if not await cb.allow_request():
            await collector.record_rejection(route.id or "", tenant.id if tenant else "", "circuit_breaker")
            return JSONResponse(
                status_code=503,
                content={"error": "circuit_breaker_open", "service": route.upstream_url},
            )

    # 7. Acquire concurrency slot (token-based, auto-expires on crash)
    tenant_id = tenant.id if tenant else None
    concurrency_token = await scheduler.acquire(tenant_id)

    try:
        # 8. Forward request (reuses persistent httpx client)
        forwarder = await _get_forwarder()
        response, duration, error = await forwarder.forward(request, route)

        # 9. Update circuit breaker state
        if cb:
            if error or (response and response.status_code >= 500):
                await cb.record_failure(duration)
            else:
                await cb.record_success(duration)

        # 10. Record metrics
        latency_ms = (time.time() - start_time) * 1000
        if error:
            await collector.record_request(route.id or "", tenant.id if tenant else "", 502, latency_ms)
            return JSONResponse(status_code=502, content={"error": "upstream_error", "detail": str(error)})

        await collector.record_request(route.id or "", tenant.id if tenant else "", response.status_code, latency_ms)
        return response

    finally:
        # Always release concurrency token — idempotent, no leak possible
        await scheduler.release(concurrency_token, tenant_id)
