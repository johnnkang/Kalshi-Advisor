"""Background auto-refresh: periodically re-runs the analysis pipeline and re-checks outcomes.

Started in the FastAPI lifespan. Runs the pipeline once at startup, then every
REFRESH_INTERVAL_SECONDS. Set the interval to 0 to disable auto-refresh entirely.
"""
from __future__ import annotations

import asyncio
import logging
import time
from typing import Optional

from .analysis.pipeline import AnalysisPipeline
from .store.tracker import refresh_outcomes

logger = logging.getLogger("kalshi.scheduler")


class RefreshScheduler:
    def __init__(self, pipeline: AnalysisPipeline, interval_seconds: int) -> None:
        self.pipeline = pipeline
        self.interval = interval_seconds
        self._task: Optional[asyncio.Task] = None
        self.next_refresh_at: Optional[float] = None
        self.last_refresh_at: Optional[float] = None

    @property
    def enabled(self) -> bool:
        return self.interval > 0

    def start(self) -> None:
        if not self.enabled:
            logger.info("Auto-refresh disabled (interval=%s).", self.interval)
            return
        if self._task is None or self._task.done():
            self._task = asyncio.create_task(self._loop(), name="kalshi-refresh")
            logger.info("Auto-refresh scheduled every %ss.", self.interval)

    async def stop(self) -> None:
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None

    async def _loop(self) -> None:
        while True:
            try:
                await self.pipeline.run()
                await refresh_outcomes(self.pipeline.store, self.pipeline.client)
                self.last_refresh_at = time.time()
                logger.info(
                    "Refresh complete: %s analyzed of %s markets.",
                    self.pipeline.last_result.analyzed_count if self.pipeline.last_result else 0,
                    self.pipeline.last_result.market_count if self.pipeline.last_result else 0,
                )
            except asyncio.CancelledError:
                raise
            except Exception:  # keep the loop alive on transient failures
                logger.exception("Scheduled refresh failed; will retry next cycle.")
            self.next_refresh_at = time.time() + self.interval
            try:
                await asyncio.sleep(self.interval)
            except asyncio.CancelledError:
                raise
