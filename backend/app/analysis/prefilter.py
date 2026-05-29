"""Cheap, deterministic screen that selects which markets are worth paying Claude to analyze.

We have no independent probability estimate yet at this stage, so we rank by *interestingness*:
liquid, actively-traded markets whose price leaves room for a view (not already near-resolved)
and that show some recent movement. The top N go to the AI layer.
"""
from __future__ import annotations

from dataclasses import dataclass

from ..config import Settings
from ..kalshi.models import Market
from . import quant


@dataclass
class Candidate:
    market: Market
    prefilter_score: float


def _is_eligible(m: Market, s: Settings) -> bool:
    if m.is_provisional or m.is_multivariate or m.is_resolved:
        return False
    if m.status not in ("active", "open"):
        return False
    imp = quant.implied_probability(m)
    if imp is None or not (s.min_price <= imp <= s.max_price):
        return False
    spread = quant.yes_spread(m)
    if spread is not None and spread > s.max_spread:
        return False
    liquid_enough = (
        m.volume_24h >= s.min_volume_24h
        or m.liquidity_dollars >= s.min_liquidity_dollars
        or m.open_interest >= s.min_volume_24h
    )
    return liquid_enough


def _interestingness(m: Market) -> float:
    liq = quant.liquidity_score(m)
    imp = quant.implied_probability(m) or 0.5
    # Uncertainty: markets near 50/50 have the most room for an analytical edge.
    uncertainty = 1.0 - abs(0.5 - imp) * 2.0  # 1.0 at p=0.5, 0.0 at p=0/1
    # Recent movement: a price that has moved recently is more likely to be re-pricing.
    movement = 0.0
    if m.previous_price is not None and m.last_price is not None:
        movement = min(1.0, abs(m.last_price - m.previous_price) * 5.0)
    return liq * (0.6 + 0.3 * uncertainty + 0.1 * movement)


def select_candidates(markets: list[Market], settings: Settings) -> list[Candidate]:
    """Return eligible markets ranked by interestingness, capped to DEEP_ANALYSIS_COUNT."""
    eligible = [m for m in markets if _is_eligible(m, settings)]
    scored = [Candidate(market=m, prefilter_score=round(_interestingness(m), 5)) for m in eligible]
    scored.sort(key=lambda c: c.prefilter_score, reverse=True)
    return scored[: settings.deep_analysis_count]
