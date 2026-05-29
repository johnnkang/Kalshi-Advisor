"""FastAPI application entrypoint."""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import get_settings
from .deps import get_pipeline
from .routers import markets, recommendations, track
from .scheduler import RefreshScheduler

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    pipeline = get_pipeline()
    # Start background auto-refresh (runs once immediately, then on the interval).
    scheduler = RefreshScheduler(pipeline, settings.refresh_interval_seconds)
    app.state.scheduler = scheduler
    scheduler.start()
    yield
    await scheduler.stop()
    await pipeline.client.aclose()
    pipeline.store.close()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Kalshi Market Analyzer & Investment Advisor",
        version="0.1.0",
        description="Reads public Kalshi market data and recommends the best investments. "
        "Informational only — not financial advice.",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # All API endpoints live under /api so the SPA and API can share one origin in production.
    meta = APIRouter(tags=["meta"])

    @meta.get("/health")
    async def health() -> dict:
        return {"status": "ok", "ai_enabled": settings.ai_enabled}

    @meta.get("/status")
    async def status() -> dict:
        pipeline = get_pipeline()
        scheduler: RefreshScheduler = app.state.scheduler
        last = pipeline.last_result
        return {
            "ai_enabled": settings.ai_enabled,
            "auto_refresh_enabled": scheduler.enabled,
            "refresh_interval_seconds": settings.refresh_interval_seconds,
            "is_running": pipeline.is_running,
            "last_refresh_at": scheduler.last_refresh_at,
            "next_refresh_at": scheduler.next_refresh_at,
            "last_run_id": last.run_id if last else None,
            "last_market_count": last.market_count if last else None,
            "last_analyzed_count": last.analyzed_count if last else None,
            "last_error": pipeline.last_error,
        }

    app.include_router(meta, prefix="/api")
    app.include_router(recommendations.router, prefix="/api")
    app.include_router(markets.router, prefix="/api")
    app.include_router(track.router, prefix="/api")

    _mount_spa(app, settings.static_dir)
    return app


def _mount_spa(app: FastAPI, static_dir: str) -> None:
    """Serve the built frontend (Vite `dist`) from "/" with SPA history fallback.

    No-op when static_dir is unset/missing (dev, where Vite serves the SPA itself).
    Registered after the /api routers so API and docs routes always take precedence.
    """
    if not static_dir or not os.path.isdir(static_dir):
        return

    assets_dir = os.path.join(static_dir, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    index_file = os.path.join(static_dir, "index.html")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa(full_path: str):
        # Serve a real file when one exists (favicon, etc.); otherwise the SPA shell.
        candidate = os.path.join(static_dir, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(index_file)


app = create_app()
