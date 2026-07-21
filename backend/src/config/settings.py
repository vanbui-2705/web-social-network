"""Application settings loaded from environment variables."""
from __future__ import annotations

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from cryptography.fernet import Fernet


DEFAULT_SECRET_KEY = "change-me-in-production-min-32-chars-please"


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://smm_user:smm_pass@localhost:5432/smm_db"
    database_url_sync: str = "postgresql://smm_user:smm_pass@localhost:5432/smm_db"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # JWT
    secret_key: str = DEFAULT_SECRET_KEY
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    credential_encryption_key: str = ""
    refresh_cookie_name: str = "smm_refresh"

    # TikTok
    tiktok_client_key: str = ""
    tiktok_client_secret: str = ""
    tiktok_redirect_uri: str = "http://localhost:8000/api/v1/auth/tiktok/callback"
    tiktok_scraper_api_key: str = ""
    tiktok_display_api_url: str = "https://open.tiktokapis.com"
    tiktok_business_api_url: str = "https://business-api.tiktok.com/open_api/v1.3"
    tiktok_oauth_state_ttl_seconds: int = 600
    tiktok_request_timeout_seconds: float = 15.0
    tiktok_request_max_attempts: int = 3
    provider_token_refresh_lead_minutes: int = 30
    scheduled_sync_minutes: int = 30
    analytics_cache_ttl_seconds: int = 300

    # Instagram / Threads
    instagram_app_id: str = ""
    instagram_app_secret: str = ""
    instagram_redirect_uri: str = "http://localhost:8000/auth/threads/callback"
    instagram_graph_version: str = "v18.0"
    threads_app_id: str = ""
    threads_app_secret: str = ""
    threads_redirect_uri: str = "https://threads-sample.meta:8000/api/v1/auth/threads/callback"
    threads_graph_api_url: str = "https://graph.threads.com"
    threads_authorization_url: str = "https://www.threads.com/oauth/authorize"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Cloudflare R2
    r2_account_id: str = ""
    r2_access_key: str = ""
    r2_secret_key: str = ""
    r2_bucket_name: str = "smm-uploads"
    r2_public_url: str = ""
    report_storage_path: str = "storage/reports"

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
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000,http://127.0.0.1:3100,http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.environment.lower() == "production":
            if self.secret_key == DEFAULT_SECRET_KEY or len(self.secret_key) < 32:
                raise ValueError("SECRET_KEY must be a non-default value of at least 32 characters")
            if not self.database_url or not self.redis_url:
                raise ValueError("DATABASE_URL and REDIS_URL are required in production")
            if not self.credential_encryption_key:
                raise ValueError("CREDENTIAL_ENCRYPTION_KEY is required in production")
            try:
                Fernet(self.credential_encryption_key.encode())
            except (TypeError, ValueError) as exc:
                raise ValueError("CREDENTIAL_ENCRYPTION_KEY must be a valid Fernet key") from exc
            if "*" in self.cors_origin_list:
                raise ValueError("CORS_ORIGINS cannot contain '*' in production")
        return self


settings = Settings()
