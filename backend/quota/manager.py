from datetime import datetime
from pathlib import Path
from typing import Tuple

import redis.asyncio as aioredis
from models.tenant import Tenant

LUA_PATH = Path(__file__).parent / "lua" / "quota_check.lua"


class QuotaManager:
    def __init__(self, redis: aioredis.Redis):
        self.redis = redis
        self._script_sha: str | None = None

    async def init(self):
        script = LUA_PATH.read_text()
        self._script_sha = await self.redis.script_load(script)

    async def check_and_consume(self, tenant: Tenant) -> Tuple[bool, str]:
        """Returns (allowed, rejection_reason). Reason is '' if allowed."""
        now = datetime.utcnow()
        daily_key = f"quota:{tenant.id}:daily:{now.strftime('%Y-%m-%d')}"
        monthly_key = f"quota:{tenant.id}:monthly:{now.strftime('%Y-%m')}"

        daily_ttl = 86400
        monthly_ttl = 86400 * 31

        result = await self.redis.evalsha(
            self._script_sha,
            2,
            daily_key,
            monthly_key,
            tenant.quota.daily_limit,
            tenant.quota.monthly_limit,
            daily_ttl,
            monthly_ttl,
        )

        allowed = bool(result[0])
        reason_code = int(result[1])
        reason = ""
        if reason_code == 1:
            reason = "daily"
        elif reason_code == 2:
            reason = "monthly"
        return allowed, reason
