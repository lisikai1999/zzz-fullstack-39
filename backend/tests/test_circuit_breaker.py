import pytest
import asyncio

from circuit_breaker.state_machine import CircuitBreaker
from models.circuit_breaker import CircuitBreakerConfig, CircuitState


@pytest.mark.asyncio
async def test_circuit_breaker_opens_on_failures(redis_client):
    config = CircuitBreakerConfig(
        failure_rate_threshold=0.5,
        window_size=20,
        wait_duration_open_seconds=5.0,
        permitted_calls_half_open=2,
    )
    cb = CircuitBreaker("test-service", config, redis_client)

    for i in range(10):
        assert await cb.allow_request() is True
        await cb.record_success(0.1)

    for i in range(11):
        assert await cb.allow_request() is True
        await cb.record_failure(0.1)

    state = await cb.get_state()
    assert state == CircuitState.OPEN

    assert await cb.allow_request() is False


@pytest.mark.asyncio
async def test_circuit_breaker_half_open_recovery(redis_client):
    config = CircuitBreakerConfig(
        failure_rate_threshold=0.5,
        window_size=20,
        wait_duration_open_seconds=0.1,
        permitted_calls_half_open=2,
    )
    cb = CircuitBreaker("test-service-2", config, redis_client)

    for i in range(20):
        await cb.allow_request()
        await cb.record_failure(0.1)

    state = await cb.get_state()
    assert state == CircuitState.OPEN

    await asyncio.sleep(0.15)
    assert await cb.allow_request() is True

    state = await cb.get_state()
    assert state == CircuitState.HALF_OPEN

    await cb.record_success(0.1)
    await cb.record_success(0.1)

    state = await cb.get_state()
    assert state == CircuitState.CLOSED


@pytest.mark.asyncio
async def test_circuit_breaker_half_open_failure_reopens(redis_client):
    config = CircuitBreakerConfig(
        failure_rate_threshold=0.5,
        window_size=20,
        wait_duration_open_seconds=0.1,
        permitted_calls_half_open=3,
    )
    cb = CircuitBreaker("test-service-3", config, redis_client)

    for i in range(20):
        await cb.allow_request()
        await cb.record_failure(0.1)

    await asyncio.sleep(0.15)
    await cb.allow_request()
    await cb.record_failure(0.1)

    state = await cb.get_state()
    assert state == CircuitState.OPEN
