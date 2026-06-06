import pytest
import time
import asyncio
from unittest.mock import AsyncMock, patch

import redis.asyncio as aioredis


@pytest.fixture
async def redis_client():
    client = aioredis.from_url("redis://localhost:6379/1", decode_responses=True)
    await client.flushdb()
    yield client
    await client.flushdb()
    await client.aclose()
