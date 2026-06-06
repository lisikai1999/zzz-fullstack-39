from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class RateLimitAlgorithm(str, Enum):
    FIXED_WINDOW = "fixed_window"
    SLIDING_WINDOW_LOG = "sliding_window_log"
    SLIDING_WINDOW_COUNTER = "sliding_window_counter"
    LEAKY_BUCKET = "leaky_bucket"
    TOKEN_BUCKET = "token_bucket"


class RateLimitRule(BaseModel):
    algorithm: RateLimitAlgorithm
    requests_per_window: int = Field(gt=0)
    window_seconds: int = Field(gt=0)
    burst_size: Optional[int] = None
    refill_rate: Optional[float] = None


class CircuitBreakerRule(BaseModel):
    failure_rate_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    slow_call_rate_threshold: float = Field(default=0.8, ge=0.0, le=1.0)
    slow_call_duration_seconds: float = Field(default=5.0, gt=0)
    window_size: int = Field(default=100, gt=0)
    wait_duration_open_seconds: float = Field(default=60.0, gt=0)
    permitted_calls_half_open: int = Field(default=3, gt=0)


class RouteConfig(BaseModel):
    id: Optional[str] = None
    path_pattern: str
    methods: list[str] = ["GET"]
    upstream_url: str
    rate_limit: Optional[RateLimitRule] = None
    circuit_breaker_enabled: bool = True
    circuit_breaker: Optional[CircuitBreakerRule] = None
    timeout_seconds: float = 30.0
    strip_prefix: Optional[str] = None
