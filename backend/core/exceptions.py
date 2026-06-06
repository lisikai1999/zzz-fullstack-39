from fastapi import HTTPException


class RateLimitExceeded(HTTPException):
    def __init__(self, retry_after: int = 60):
        super().__init__(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(retry_after)},
        )


class CircuitBreakerOpen(HTTPException):
    def __init__(self, service_id: str):
        super().__init__(
            status_code=503,
            detail=f"Circuit breaker open for service: {service_id}",
        )


class QuotaExceeded(HTTPException):
    def __init__(self, quota_type: str = "daily"):
        super().__init__(
            status_code=429,
            detail=f"Quota exceeded ({quota_type})",
        )


class UpstreamError(HTTPException):
    def __init__(self, status_code: int = 502, detail: str = "Upstream error"):
        super().__init__(status_code=status_code, detail=detail)
