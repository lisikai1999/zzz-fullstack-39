import time
from typing import Tuple, Optional

import httpx
from fastapi import Request
from fastapi.responses import Response, StreamingResponse
from models.route import RouteConfig
from config import settings


class RequestForwarder:
    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(settings.upstream_timeout, connect=5.0),
            limits=httpx.Limits(
                max_connections=settings.max_connections,
                max_keepalive_connections=settings.max_keepalive,
            ),
            follow_redirects=False,
        )

    async def forward(self, request: Request, route: RouteConfig) -> Tuple[Optional[Response], float, Optional[Exception]]:
        upstream_url = self._build_url(request, route)
        headers = self._filter_headers(dict(request.headers))
        body = await request.body()

        start = time.time()
        try:
            resp = await self.client.request(
                method=request.method,
                url=upstream_url,
                headers=headers,
                content=body,
                timeout=route.timeout_seconds,
            )
            duration = time.time() - start
            return Response(
                content=resp.content,
                status_code=resp.status_code,
                headers=dict(resp.headers),
            ), duration, None
        except httpx.TimeoutException as e:
            duration = time.time() - start
            return None, duration, e
        except httpx.HTTPError as e:
            duration = time.time() - start
            return None, duration, e

    def _build_url(self, request: Request, route: RouteConfig) -> str:
        path = request.url.path
        if route.strip_prefix and path.startswith(route.strip_prefix):
            path = path[len(route.strip_prefix):]
        upstream = route.upstream_url.rstrip("/")
        query = str(request.url.query)
        url = f"{upstream}{path}"
        if query:
            url = f"{url}?{query}"
        return url

    def _filter_headers(self, headers: dict) -> dict:
        hop_by_hop = {
            "connection", "keep-alive", "proxy-authenticate",
            "proxy-authorization", "te", "trailers",
            "transfer-encoding", "upgrade", "host",
        }
        return {k: v for k, v in headers.items() if k.lower() not in hop_by_hop}

    async def close(self):
        await self.client.aclose()
