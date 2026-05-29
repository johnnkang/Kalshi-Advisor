"""Outcome tracking + Track Record metrics.

Re-checks markets we previously recommended, records their settled result, and computes how
the picks performed: hit rate, average ROI, and a Brier score for probability calibration.
"""
from __future__ import annotations

from typing import Any

from ..kalshi.client import KalshiClient
from .db import Store


async def refresh_outcomes(store: Store, client: KalshiClient) -> int:
    """Look up settled results for recommended markets not yet recorded. Returns count added."""
    already = store.settled_tickers()
    todo = [t for t in store.distinct_recommended_tickers() if t not in already]
    added = 0
    for ticker in todo:
        market = await client.get_market(ticker)
        if market and market.is_resolved:
            store.upsert_outcome(ticker, market.result)
            added += 1
    return added


def compute_track_record(store: Store) -> dict[str, Any]:
    """Aggregate performance over all graded recommendations."""
    graded = store.graded_recommendations()
    if not graded:
        return {
            "graded_count": 0,
            "hit_rate": None,
            "avg_roi": None,
            "brier_score": None,
            "total_pnl_per_contract": None,
            "picks": [],
        }

    wins = 0
    roi_sum = 0.0
    pnl_sum = 0.0
    brier_sum = 0.0
    picks: list[dict[str, Any]] = []

    for r in graded:
        side = r["side"]
        outcome = r["outcome"]  # "yes" / "no"
        entry = r["entry_price"] or 0.0
        won = (side == "YES" and outcome == "yes") or (side == "NO" and outcome == "no")
        # Per-contract P&L: win -> (1 - entry); lose -> -entry.
        pnl = (1.0 - entry) if won else -entry
        roi = (pnl / entry) if entry > 0 else 0.0

        # Brier: our stated probability for the side that actually happened.
        fair = r["fair_prob"]
        if fair is not None:
            realized = 1.0 if won else 0.0
            brier_sum += (fair - realized) ** 2

        wins += int(won)
        roi_sum += roi
        pnl_sum += pnl
        picks.append(
            {
                "ticker": r["ticker"],
                "title": r["title"],
                "category": r["category"],
                "side": side,
                "entry_price": entry,
                "fair_prob": fair,
                "confidence": r["confidence"],
                "outcome": outcome,
                "won": won,
                "pnl_per_contract": round(pnl, 4),
                "roi": round(roi, 4),
                "created_at": r["created_at"],
            }
        )

    n = len(graded)
    n_with_prob = sum(1 for r in graded if r["fair_prob"] is not None)
    return {
        "graded_count": n,
        "hit_rate": round(wins / n, 4),
        "avg_roi": round(roi_sum / n, 4),
        "total_pnl_per_contract": round(pnl_sum, 4),
        "brier_score": round(brier_sum / n_with_prob, 4) if n_with_prob else None,
        "picks": picks,
    }
