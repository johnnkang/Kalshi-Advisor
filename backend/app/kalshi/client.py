"""Read-only async client for the public Kalshi REST API.

No authentication is required for market data — auth is only needed to place orders, which
this app deliberately never does. Includes pagination, retry/backoff, and a small TTL cache.
"""
from __future__ import annotations

import asyncio
import time
from typing import Any, Optional

import httpx

from ..config import Settings, get_settings
from .models import Event, Market


class _TTLCache:
    def __init__(self, ttl_seconds: float) -> None:
        self.ttl = ttl_seconds
        self._store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Optional[Any]:
        hit = self._store.get(key)
        if not hit:
            return None
        ts, value = hit
        if time.monotonic() - ts > self.ttl:
            self._store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        self._store[key] = (time.monotonic(), value)


class KalshiClient:
    def __init__(self, settings: Optional[Settings] = None) -> None:
        self.settings = settings or get_settings()
        self._client = httpx.AsyncClient(
            base_url=self.settings.kalshi_base_url,
            timeout=httpx.Timeout(30.0),
            headers={"Accept": "application/json", "User-Agent": "kalshi-advisor/0.1"},
        )
        # Metadata changes rarely; short cache avoids hammering per-IP limits.
        self._cache = _TTLCache(ttl_seconds=60.0)

    async def aclose(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> "KalshiClient":
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.aclose()

    async def _get(self, path: str, params: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        last_exc: Optional[Exception] = None
        for attempt in range(4):
            try:
                resp = await self._client.get(path, params=params)
                if resp.status_code == 429:
                    await asyncio.sleep(1.5 * (attempt + 1))
                    continue
                resp.raise_for_status()
                return resp.json()
            except (httpx.HTTPError, httpx.TimeoutException) as exc:  # noqa: PERF203
                last_exc = exc
                await asyncio.sleep(0.5 * (attempt + 1))
        raise RuntimeError(f"Kalshi GET {path} failed after retries: {last_exc}")

    # --- Events (preferred: clean titles + categories + nested markets) ---
    async def get_events(
        self, *, status: str = "open", with_nested_markets: bool = True
    ) -> list[Event]:
        cache_key = f"events:{status}:{with_nested_markets}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        events: list[Event] = []
        cursor: Optional[str] = None
        for _ in range(self.settings.kalshi_max_pages):
            params: dict[str, Any] = {
                "status": status,
                "limit": self.settings.kalshi_page_limit,
                "with_nested_markets": str(with_nested_markets).lower(),
            }
            if cursor:
                params["cursor"] = cursor
            data = await self._get("/events", params)
            events.extend(Event.from_api(e) for e in data.get("events", []))
            cursor = data.get("cursor") or None
            if not cursor:
                break
        self._cache.set(cache_key, events)
        return events

    async def get_open_markets(self) -> list[Market]:
        """Flatten all open events into their constituent markets."""
        events = await self.get_events(status="open", with_nested_markets=True)
        markets: list[Market] = []
        for ev in events:
            markets.extend(ev.markets)
        return markets

    # --- Single market ---
    async def get_market(self, ticker: str) -> Optional[Market]:
        cache_key = f"market:{ticker}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached
        data = await self._get(f"/markets/{ticker}")
        raw = data.get("market")
        if not raw:
            return None
        market = Market.from_api(raw)
        self._cache.set(cache_key, market)
        return market

    async def get_orderbook(self, ticker: str) -> dict[str, Any]:
        data = await self._get(f"/markets/{ticker}/orderbook")
        return data.get("orderbook", {})

    async def get_candlesticks(
        self, series_ticker: str, ticker: str, *, period_interval: int = 60
    ) -> list[dict[str, Any]]:
        """Recent price history. Degrades gracefully (returns []) if unavailable."""
        if not series_ticker:
            return []
        try:
            data = await self._get(
                f"/series/{series_ticker}/markets/{ticker}/candlesticks",
                {"period_interval": period_interval},
            )
            return data.get("candlesticks", []) or []
        except RuntimeError:
            return []
