import json
import re
from typing import Optional
import redis.asyncio as aioredis
from models.route import RouteConfig


class RouteEntry:
    __slots__ = ("route", "regex", "segments")

    def __init__(self, route: RouteConfig):
        self.route = route
        pattern = re.sub(r"\{[^}]+\}", r"[^/]+", route.path_pattern)
        self.regex = re.compile(f"^{pattern}(/.*)?$")
        self.segments = route.path_pattern.strip("/").count("/") + 1


class UpstreamRegistry:
    """
    In-memory route table rebuilt from Redis on changes.
    Routes indexed by first path segment for O(1) bucket lookup,
    then linear scan within the bucket (typically 1-3 routes per prefix).
    Sorted longest-match-first within each bucket.
    """

    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self._index: dict[str, list[RouteEntry]] = {}
        self._all_routes: list[RouteEntry] = []
        self._version: str | None = None

    async def refresh_if_needed(self):
        version = await self.redis.get("route:version")
        if version == self._version and self._version is not None:
            return
        await self._rebuild_index()
        self._version = version

    async def _rebuild_index(self):
        route_ids = await self.redis.smembers("route:ids")
        if not route_ids:
            self._index = {}
            self._all_routes = []
            return

        pipe = self.redis.pipeline()
        for rid in route_ids:
            pipe.get(f"route:config:{rid}")
        results = await pipe.execute()

        index: dict[str, list[RouteEntry]] = {}
        all_entries: list[RouteEntry] = []

        for data in results:
            if not data:
                continue
            route = RouteConfig(**json.loads(data))
            entry = RouteEntry(route)
            all_entries.append(entry)
            prefix = self._first_segment(route.path_pattern)
            index.setdefault(prefix, []).append(entry)

        for entries in index.values():
            entries.sort(key=lambda e: e.segments, reverse=True)

        self._index = index
        self._all_routes = sorted(all_entries, key=lambda e: e.segments, reverse=True)

    def match_route(self, path: str, method: str) -> Optional[RouteConfig]:
        prefix = self._first_segment(path)
        candidates = self._index.get(prefix, self._all_routes)

        method_upper = method.upper()
        for entry in candidates:
            if method_upper not in (m.upper() for m in entry.route.methods):
                continue
            if entry.regex.match(path):
                return entry.route

        if candidates is not self._all_routes:
            for entry in self._all_routes:
                if method_upper not in (m.upper() for m in entry.route.methods):
                    continue
                if entry.regex.match(path):
                    return entry.route

        return None

    @staticmethod
    def _first_segment(path: str) -> str:
        stripped = path.lstrip("/")
        idx = stripped.find("/")
        if idx == -1:
            return stripped
        return stripped[:idx]
