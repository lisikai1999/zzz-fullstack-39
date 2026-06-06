import pytest

from quota.manager import QuotaManager
from models.tenant import Tenant, QuotaConfig, PriorityLevel


@pytest.mark.asyncio
async def test_quota_allows_within_limit(redis_client):
    manager = QuotaManager(redis_client)
    await manager.init()

    tenant = Tenant(
        id="t1", name="Test", api_key="key1",
        priority=PriorityLevel.NORMAL,
        quota=QuotaConfig(daily_limit=5, monthly_limit=100),
    )

    for i in range(5):
        allowed, reason = await manager.check_and_consume(tenant)
        assert allowed is True
        assert reason == ""


@pytest.mark.asyncio
async def test_quota_rejects_over_daily_limit(redis_client):
    manager = QuotaManager(redis_client)
    await manager.init()

    tenant = Tenant(
        id="t2", name="Test", api_key="key2",
        priority=PriorityLevel.NORMAL,
        quota=QuotaConfig(daily_limit=3, monthly_limit=100),
    )

    for i in range(3):
        allowed, _ = await manager.check_and_consume(tenant)
        assert allowed is True

    allowed, reason = await manager.check_and_consume(tenant)
    assert allowed is False
    assert reason == "daily"
