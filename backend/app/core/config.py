"""Application settings resolved cleanly from environment variables."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "AutoContent Studio API"
    app_env: Literal["development", "test", "production"] = "development"
    api_v1_prefix: str = "/api/v1"

    # Public Portfolio & Demo Mode Controls
    demo_mode: bool = True
    mvp_auto_workspace: bool = False
    auto_create_tables: bool = False
    demo_force_mock: bool = False
    demo_session_cookie_name: str = "autocontent_demo_session"
    demo_session_ttl_hours: int = 24
    demo_session_hourly_ai_limit: int = Field(default=15, ge=1)
    demo_global_daily_ai_limit: int = Field(default=200, ge=1)
    demo_image_batch_max_files: int = Field(default=10, ge=1, le=30)
    demo_image_batch_max_file_mb: int = Field(default=10, ge=1, le=25)
    image_tools_hourly_ip_limit: int = Field(default=30, ge=1)

    # Media Upload Caps
    max_image_upload_mb: int = Field(default=15, ge=1)
    max_video_upload_mb: int = Field(default=25, ge=1)

    # URLs & CORS
    api_base_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"

    # Database
    database_url: str = "sqlite:///./autocontent.db"

    # Secrets
    token_encryption_key: str = "dev-insecure-change-me-32-byte-secret-key"
    jwt_secret_key: str = "dev-insecure-change-me-jwt-signing-secret"

    # Gemini AI
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash-lite"
    gemini_http_timeout_ms: int = 10_000
    ai_call_budget_seconds: float = 24.0

    # Cloudflare R2 Storage
    r2_account_id: str = ""
    r2_access_key_id: str = ""
    r2_secret_access_key: str = ""
    r2_bucket_name: str = ""
    r2_public_base_url: str = ""
    media_root: str = "./media"

    # Optional Private Meta Integration (must remain unset in public DEMO_MODE)
    facebook_app_id: str = ""
    facebook_app_secret: str = ""
    facebook_access_token: str = ""
    facebook_page_id: str = ""
    facebook_graph_version: str = "v21.0"

    @property
    def media_root_path(self) -> Path:
        return Path(self.media_root).resolve()

    @property
    def r2_configured(self) -> bool:
        return bool(
            self.r2_account_id
            and self.r2_access_key_id
            and self.r2_secret_access_key
            and self.r2_bucket_name
        )

    @property
    def cors_origins(self) -> list[str]:
        origins = [self.frontend_url.rstrip("/")]
        if self.app_env != "production":
            for local in (
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost:3001",
                "http://127.0.0.1:3001",
            ):
                if local not in origins:
                    origins.append(local)
        return [o for o in origins if o]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


def clear_settings_cache() -> None:
    get_settings.cache_clear()
