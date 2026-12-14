"""
Application configuration

This module exposes a singleton `settings` instance that can be imported
throughout the project (e.g., from config import settings).
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class PaddleSyncAPISettings(BaseSettings):
    # Load .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,  # never print secrets in validation errors
    )

    # FastAPI application
    APP_NAME: str = "PaddleSync"
    APP_DESCRIPTION: str = "Bridge between Paddle events and DB. Listen, validates and update data in Postgres."

    # Public base URL of the download storage (Cloudflare R2 bucket), e.g. "https://download.fcpxstudio.shop".
    # Product custom_data `download` paths are relative to it; PaddleSync stores the full URL
    # (ProductVersion.download_url), the only service that needs this. Required: the service doesn't start without it
    DOWNLOAD_STORAGE_BASE_URL: str

    # Website catalog cache (see website.py): POSTed after a product or price is written, so a new
    # version or price shows at once. Optional: either empty, no call (the site refreshes every 5 minutes)
    WEB_REVALIDATE_URL: str = ""
    REVALIDATE_SECRET: str = ""


settings = PaddleSyncAPISettings() # type: ignore