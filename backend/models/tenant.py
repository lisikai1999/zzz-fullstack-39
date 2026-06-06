from enum import IntEnum
from typing import Optional
from pydantic import BaseModel, Field


class PriorityLevel(IntEnum):
    LOW = 1
    NORMAL = 5
    HIGH = 10
    CRITICAL = 20


class QuotaConfig(BaseModel):
    daily_limit: int = Field(gt=0)
    monthly_limit: int = Field(gt=0)


class Tenant(BaseModel):
    id: Optional[str] = None
    name: str
    api_key: str
    priority: PriorityLevel = PriorityLevel.NORMAL
    quota: QuotaConfig
    enabled: bool = True
    fallback_response: Optional[dict] = None
