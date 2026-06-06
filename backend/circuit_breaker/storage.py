import time
import json
from typing import Optional
import redis.asyncio as aioredis
from models.circuit_breaker import CircuitState, CircuitBreakerConfig


class CircuitBreakerStorage:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis

    def _key(self, service_id: str) -> str:
        return f"cb:{service_id}"

    def _calls_key(self, service_id: str) -> str:
        return f"cb:{service_id}:calls"

    async def get_state(self, service_id: str) -> CircuitState:
        state = await self.redis.hget(self._key(service_id), "state")
        if state is None:
            return CircuitState.CLOSED
        return CircuitState(state)

    async def set_state(self, service_id: str, state: CircuitState):
        now = time.time()
        mapping = {"state": state.value, "last_transition": str(now)}
        if state == CircuitState.OPEN:
            mapping["opened_at"] = str(now)
            mapping["half_open_calls"] = "0"
            mapping["half_open_success"] = "0"
        elif state == CircuitState.HALF_OPEN:
            mapping["half_open_calls"] = "0"
            mapping["half_open_success"] = "0"
        elif state == CircuitState.CLOSED:
            mapping["half_open_calls"] = "0"
            mapping["half_open_success"] = "0"
        pipe = self.redis.pipeline()
        pipe.hset(self._key(service_id), mapping=mapping)
        pipe.sadd("cb:service_ids", service_id)
        await pipe.execute()

    async def get_opened_at(self, service_id: str) -> Optional[float]:
        val = await self.redis.hget(self._key(service_id), "opened_at")
        return float(val) if val else None

    async def get_half_open_calls(self, service_id: str) -> int:
        val = await self.redis.hget(self._key(service_id), "half_open_calls")
        return int(val) if val else 0

    async def incr_half_open_calls(self, service_id: str) -> int:
        return await self.redis.hincrby(self._key(service_id), "half_open_calls", 1)

    async def incr_half_open_success(self, service_id: str) -> int:
        return await self.redis.hincrby(self._key(service_id), "half_open_success", 1)

    async def get_half_open_success(self, service_id: str) -> int:
        val = await self.redis.hget(self._key(service_id), "half_open_success")
        return int(val) if val else 0

    async def record_call(self, service_id: str, failed: bool, slow: bool):
        now = time.time()
        entry = json.dumps({"t": now, "f": int(failed), "s": int(slow)})
        key = self._calls_key(service_id)
        await self.redis.lpush(key, entry)
        await self.redis.ltrim(key, 0, 199)
        await self.redis.expire(key, 600)

    async def get_metrics(self, service_id: str, window_size: int) -> dict:
        key = self._calls_key(service_id)
        entries = await self.redis.lrange(key, 0, window_size - 1)
        total = len(entries)
        if total == 0:
            return {"total": 0, "failures": 0, "slow": 0, "failure_rate": 0.0, "slow_rate": 0.0}
        failures = 0
        slow = 0
        for raw in entries:
            entry = json.loads(raw)
            failures += entry["f"]
            slow += entry["s"]
        return {
            "total": total,
            "failures": failures,
            "slow": slow,
            "failure_rate": failures / total,
            "slow_rate": slow / total,
        }

    async def get_all_states(self) -> list[dict]:
        service_ids = await self.redis.smembers("cb:service_ids")
        if not service_ids:
            return []
        pipe = self.redis.pipeline()
        for sid in service_ids:
            pipe.hgetall(self._key(sid))
        results = await pipe.execute()
        states = []
        for sid, data in zip(service_ids, results):
            if data:
                states.append({"service_id": sid, **data})
        return states
