from pydantic import BaseModel
from typing import Optional


class MetricEvent(BaseModel):
    event_type: str
    route_id: str
    tenant_id: Optional[str] = None
    status_code: int = 0
    latency_ms: float = 0.0
    timestamp: float = 0.0


class MetricsSummary(BaseModel):
    total_requests: int = 0
    rejected_requests: int = 0
    rejection_rate: float = 0.0
    avg_latency_ms: float = 0.0
    requests_per_second: float = 0.0
