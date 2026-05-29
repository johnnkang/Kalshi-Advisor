"""Pydantic models for Kalshi public API objects.

The current Kalshi API returns prices as dollar-denominated strings in the range
"0.0000".."1.0000" (which equals the implied probability) and volume/open-interest as
floating-point strings with an `_fp` suffix. We parse those into plain floats here so the
rest of the app works in clean probability/units terms.
"""
from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


def _to_float(value: Any) -> Optional[float]:
    """Parse Kalshi's string-encoded numbers; return None when absent/blank."""
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


class Market(BaseModel):
    """A single tradeable binary market, normalized to probabilities (0..1)."""

    ticker: str
    event_ticker: str = ""
    title: str = ""
    subtitle: str = ""  # yes_sub_title — the specific outcome being priced
    category: str = ""  # filled in from the parent event
    status: str = ""
    market_type: str = ""
    is_provisional: bool = False

    # Prices (already probabilities, 0..1)
    yes_bid: Optional[float] = None
    yes_ask: Optional[float] = None
    no_bid: Optional[float] = None
    no_ask: Optional[float] = None
    last_price: Optional[float] = None
    previous_price: Optional[float] = None

    # Activity / liquidity
    volume: float = 0.0
    volume_24h: float = 0.0
    open_interest: float = 0.0
    liquidity_dollars: float = 0.0

    # Timing & settlement
    open_time: Optional[str] = None
    close_time: Optional[str] = None
    result: str = ""  # "yes", "no", or "" when unresolved

    series_ticker: str = ""

    @classmethod
    def from_api(cls, raw: dict[str, Any], *, category: str = "", series_ticker: str = "") -> "Market":
        return cls(
            ticker=raw.get("ticker", ""),
            event_ticker=raw.get("event_ticker", ""),
            title=raw.get("title", "") or "",
            subtitle=raw.get("yes_sub_title", "") or raw.get("subtitle", "") or "",
            category=category,
            status=raw.get("status", "") or "",
            market_type=raw.get("market_type", "") or "",
            is_provisional=bool(raw.get("is_provisional", False)),
            yes_bid=_to_float(raw.get("yes_bid_dollars")),
            yes_ask=_to_float(raw.get("yes_ask_dollars")),
            no_bid=_to_float(raw.get("no_bid_dollars")),
            no_ask=_to_float(raw.get("no_ask_dollars")),
            last_price=_to_float(raw.get("last_price_dollars")),
            previous_price=_to_float(raw.get("previous_price_dollars")),
            volume=_to_float(raw.get("volume_fp")) or 0.0,
            volume_24h=_to_float(raw.get("volume_24h_fp")) or 0.0,
            open_interest=_to_float(raw.get("open_interest_fp")) or 0.0,
            liquidity_dollars=_to_float(raw.get("liquidity_dollars")) or 0.0,
            open_time=raw.get("open_time"),
            close_time=raw.get("close_time"),
            result=raw.get("result", "") or "",
            series_ticker=series_ticker or raw.get("series_ticker", "") or "",
        )

    @property
    def is_resolved(self) -> bool:
        return self.result in ("yes", "no")

    @property
    def is_multivariate(self) -> bool:
        """Auto-generated multi-game parlay markets — noise we filter out."""
        return self.event_ticker.startswith("KXMVE") or self.ticker.startswith("KXMVE")

    def display_name(self) -> str:
        if self.subtitle and self.subtitle not in self.title:
            return f"{self.title} — {self.subtitle}"
        return self.title or self.ticker


class Event(BaseModel):
    """A group of related markets (carries the human category + title)."""

    event_ticker: str
    series_ticker: str = ""
    title: str = ""
    sub_title: str = ""
    category: str = ""
    mutually_exclusive: bool = False
    markets: list[Market] = Field(default_factory=list)

    @classmethod
    def from_api(cls, raw: dict[str, Any]) -> "Event":
        category = raw.get("category", "") or ""
        series_ticker = raw.get("series_ticker", "") or ""
        markets = [
            Market.from_api(m, category=category, series_ticker=series_ticker)
            for m in (raw.get("markets") or [])
        ]
        return cls(
            event_ticker=raw.get("event_ticker", ""),
            series_ticker=series_ticker,
            title=raw.get("title", "") or "",
            sub_title=raw.get("sub_title", "") or "",
            category=category,
            mutually_exclusive=bool(raw.get("mutually_exclusive", False)),
            markets=markets,
        )
