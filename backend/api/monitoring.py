import json
import asyncio
from fastapi import APIRouter, Request
from sse_starlette.sse import EventSourceResponse

from core.redis import get_redis
from monitoring.aggregator import MetricsAggregator
from circuit_breaker.storage import CircuitBreakerStorage

router = APIRouter()


@router.get("/metrics")
async def get_metrics(window: int = 60):
    r = await get_redis()
    aggregator = MetricsAggregator(r)
    return await aggregator.get_summary(window)


@router.get("/time-series")
async def get_time_series(window: int = 300):
    r = await get_redis()
    aggregator = MetricsAggregator(r)
    return await aggregator.get_time_series(window)


@router.get("/circuit-breakers")
async def get_circuit_breakers():
    r = await get_redis()
    storage = CircuitBreakerStorage(r)
    return await storage.get_all_states()


@router.get("/stream")
async def monitoring_stream(request: Request):
    async def event_generator():
        r = await get_redis()
        aggregator = MetricsAggregator(r)
        cb_storage = CircuitBreakerStorage(r)

        while True:
            if await request.is_disconnected():
                break

            summary = await aggregator.get_summary(60)
            time_series = await aggregator.get_time_series(300)
            circuit_breakers = await cb_storage.get_all_states()

            data = {
                "summary": summary,
                "time_series": time_series[-30:],
                "circuit_breakers": circuit_breakers,
            }

            yield {"event": "metrics", "data": json.dumps(data)}
            await asyncio.sleep(1)

    return EventSourceResponse(event_generator())
