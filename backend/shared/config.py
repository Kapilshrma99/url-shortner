from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "url-shortener"
    database_url: str = "postgresql+asyncpg://url_user:url_pass@postgres:5432/url_shortener"
    sync_database_url: str = "postgresql://url_user:url_pass@postgres:5432/url_shortener"
    redis_url: str = "redis://redis:6379/0"
    kafka_bootstrap_servers: str = "kafka:9092"
    kafka_topic: str = "click-events"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 1440
    jwt_algorithm: str = "HS256"
    redirect_cache_ttl_seconds: int = 3600
    negative_cache_ttl_seconds: int = 60
    default_domain: str = "sho.rt"
    public_api_base: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"


settings = Settings()
