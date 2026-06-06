from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware

from core.redis import get_redis, close_redis
from core.dependencies import require_admin
from api import gateway, routes, tenants, monitoring, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    await get_redis()
    yield
    await close_redis()


app = FastAPI(title="API Gateway", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/health", tags=["health"])
app.include_router(
    routes.router,
    prefix="/api/management/routes",
    tags=["routes"],
    dependencies=[Depends(require_admin)],
)
app.include_router(
    tenants.router,
    prefix="/api/management/tenants",
    tags=["tenants"],
    dependencies=[Depends(require_admin)],
)
app.include_router(monitoring.router, prefix="/api/monitoring", tags=["monitoring"])
app.include_router(gateway.router, tags=["gateway"])
