from enum import Enum
from typing import Optional
from pydantic import BaseModel


class CircuitState(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreakerConfig(BaseModel):
    failure_rate_threshold: float = 0.5
    slow_call_rate_threshold: float = 0.8
    slow_call_duration_seconds: float = 5.0
    window_size: int = 100
    wait_duration_open_seconds: float = 60.0
    permitted_calls_half_open: int = 3


class CircuitBreakerState(BaseModel):
    service_id: str
    state: CircuitState = CircuitState.CLOSED
    failure_count: int = 0
    slow_count: int = 0
    total_count: int = 0
    last_failure_time: Optional[float] = None
    opened_at: Optional[float] = None
