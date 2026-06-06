import time
import redis.asyncio as aioredis
from models.circuit_breaker import CircuitState, CircuitBreakerConfig
from circuit_breaker.storage import CircuitBreakerStorage


class CircuitBreaker:
    def __init__(self, service_id: str, config: CircuitBreakerConfig, redis: aioredis.Redis):
        self.service_id = service_id
        self.config = config
        self.storage = CircuitBreakerStorage(redis)

    async def allow_request(self) -> bool:
        state = await self.storage.get_state(self.service_id)

        if state == CircuitState.CLOSED:
            return True

        if state == CircuitState.OPEN:
            opened_at = await self.storage.get_opened_at(self.service_id)
            if opened_at and (time.time() - opened_at) >= self.config.wait_duration_open_seconds:
                await self.storage.set_state(self.service_id, CircuitState.HALF_OPEN)
                return True
            return False

        if state == CircuitState.HALF_OPEN:
            current_calls = await self.storage.get_half_open_calls(self.service_id)
            if current_calls < self.config.permitted_calls_half_open:
                await self.storage.incr_half_open_calls(self.service_id)
                return True
            return False

        return False

    async def record_success(self, duration: float):
        state = await self.storage.get_state(self.service_id)
        is_slow = duration > self.config.slow_call_duration_seconds

        if state == CircuitState.HALF_OPEN:
            success_count = await self.storage.incr_half_open_success(self.service_id)
            if success_count >= self.config.permitted_calls_half_open:
                await self.storage.set_state(self.service_id, CircuitState.CLOSED)
        elif state == CircuitState.CLOSED:
            await self.storage.record_call(self.service_id, failed=False, slow=is_slow)
            await self._evaluate_thresholds()

    async def record_failure(self, duration: float = 0.0):
        state = await self.storage.get_state(self.service_id)

        if state == CircuitState.HALF_OPEN:
            await self.storage.set_state(self.service_id, CircuitState.OPEN)
        elif state == CircuitState.CLOSED:
            await self.storage.record_call(self.service_id, failed=True, slow=False)
            await self._evaluate_thresholds()

    async def _evaluate_thresholds(self):
        metrics = await self.storage.get_metrics(self.service_id, self.config.window_size)
        if metrics["total"] < 10:
            return
        if metrics["failure_rate"] > self.config.failure_rate_threshold:
            await self.storage.set_state(self.service_id, CircuitState.OPEN)
        elif metrics["slow_rate"] > self.config.slow_call_rate_threshold:
            await self.storage.set_state(self.service_id, CircuitState.OPEN)

    async def get_state(self) -> CircuitState:
        return await self.storage.get_state(self.service_id)
