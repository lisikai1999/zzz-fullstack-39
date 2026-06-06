from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    redis_url: str = "redis://localhost:6379/0"
    gateway_port: int = 8000
    upstream_timeout: float = 30.0
    max_connections: int = 200
    max_keepalive: int = 50
    monitoring_stream_key: str = "monitoring:events"
    monitoring_stream_maxlen: int = 100000
    overload_threshold: float = 0.85
    admin_token: str = "changeme-admin-token"
    gateway_capacity: int = 1000

    class Config:
        env_file = ".env"


settings = Settings()
