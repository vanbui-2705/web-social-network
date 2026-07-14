"""App settings from environment variables"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://smm_user:smm_pass@localhost:5432/smm_db"
    database_url_sync: str = "postgresql://smm_user:smm_pass@localhost:5432/smm_db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    secret_key: str = "change-me-in-production-min-32-chars-please"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7

    # TikTok
    tiktok_client_key: str = ""
    tiktok_client_secret: str = ""
    tiktok_redirect_uri: str = "http://localhost:8000/auth/tiktok/callback"
    tiktok_scraper_api_key: str = ""

    # Instagram / Threads
    instagram_app_id: str = ""
    instagram_app_secret: str = ""
    instagram_redirect_uri: str = "http://localhost:8000/auth/threads/callback"
    instagram_graph_version: str = "v18.0"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Cloudflare R2
    r2_account_id: str = ""
    r2_access_key: str = ""
    r2_secret_key: str = ""
    r2_bucket_name: str = "smm-uploads"
    r2_public_url: str = ""

    # Email
    resend_api_key: str = ""
    email_from: str = "noreply@localhost"

    # Frontend URLs
    next_public_api_url: str = "http://localhost:8000"
    next_public_app_url: str = "http://localhost:3000"

    # Monitoring
    sentry_dsn: str = ""
    uptime_robot_api_key: str = ""

    # App
    environment: str = "development"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    model_config = {"env_file": ".env"}


settings = Settings()
