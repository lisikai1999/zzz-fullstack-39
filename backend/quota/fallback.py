from fastapi.responses import JSONResponse
from models.tenant import Tenant


class FallbackResponder:
    async def get_fallback_response(self, tenant: Tenant, reason: str = "rate_limited") -> JSONResponse:
        content = {
            "error": reason,
            "message": "Request rejected. Please retry later.",
        }
        if tenant.fallback_response:
            content["fallback_data"] = tenant.fallback_response

        retry_after = 60
        if reason == "daily":
            retry_after = 3600
        elif reason == "monthly":
            retry_after = 86400

        return JSONResponse(
            status_code=429,
            content=content,
            headers={"Retry-After": str(retry_after)},
        )
