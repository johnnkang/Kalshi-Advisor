"""Application configuration, loaded from environment / .env file."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- Anthropic / Claude ---
    anthropic_api_key: str = ""
    claude_model: str = "claude-opus-4-8"
    enable_web_search: bool = True

    # --- Analysis knobs ---
    deep_analysis_count: int = 20
    refresh_interval_seconds: int = 900

    # --- Pre-filter thresholds ---
    min_volume_24h: float = 50.0
    min_liquidity_dollars: float = 100.0
    # Markets priced outside this band are near-resolved; skip for AI.
    min_price: float = 0.03
    max_price: float = 0.97
    # Widest acceptable bid/ask spread (in probability) to consider tradeable.
    max_spread: float = 0.15

    # --- Risk sizing ---
    kelly_fraction: float = 0.5

    # --- Storage ---
    db_path: str = "data/kalshi_advisor.db"

    # --- Kalshi API (public, read-only) ---
    kalshi_base_url: str = "https://api.elections.kalshi.com/trade-api/v2"
    kalshi_max_pages: int = 30  # safety cap on pagination
    kalshi_page_limit: int = 200

    # --- Server ---
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    # Directory of the built frontend (Vite `dist`). When set and present, FastAPI serves
    # the SPA from "/" so the app runs as a single origin in production. Empty in dev.
    static_dir: str = ""

    @property
    def ai_enabled(self) -> bool:
        return bool(self.anthropic_api_key.strip())

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
