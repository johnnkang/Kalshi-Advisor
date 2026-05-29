"""Market browse / search / single-market analysis endpoints."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from ..analysis import quant
from ..analysis.pipeline import AnalysisPipeline
from ..deps import get_pipeline

router = APIRouter(tags=["markets"])


def _market_summary(m, metrics) -> dict[str, Any]:
    return {
        "ticker": m.ticker,
        "title": m.title,
        "subtitle": m.subtitle,
        "category": m.category,
        "close_time": m.close_time,
        "implied_prob": metrics.implied_prob,
        "spread": metrics.spread,
        "liquidity_score": metrics.liquidity_score,
        "volume_24h": m.volume_24h,
        "open_interest": m.open_interest,
    }


@router.get("/markets")
async def list_markets(
    q: str = Query("", description="Case-insensitive title/subtitle search"),
    category: str = Query("", description="Filter by category"),
    limit: int = Query(50, ge=1, le=200),
    pipeline: AnalysisPipeline = Depends(get_pipeline),
) -> dict[str, Any]:
    markets = await pipeline.client.get_open_markets()
    # Hide noise (auto-generated parlays, provisional, resolved).
    markets = [m for m in markets if not m.is_multivariate and not m.is_provisional and not m.is_resolved]
    if q:
        ql = q.lower()
        markets = [m for m in markets if ql in m.title.lower() or ql in m.subtitle.lower()]
    if category:
        cl = category.lower()
        markets = [m for m in markets if m.category.lower() == cl]

    markets = markets[:limit]
    items = [_market_summary(m, quant.compute_metrics(m, None)) for m in markets]
    return {"count": len(items), "markets": items}


@router.get("/markets/{ticker}/analysis")
async def analyze_market(
    ticker: str,
    refresh: bool = Query(False, description="Bypass cache and re-run AI analysis"),
    pipeline: AnalysisPipeline = Depends(get_pipeline),
) -> dict[str, Any]:
    rec = await pipeline.analyze_ticker(ticker, use_cache=not refresh)
    if rec is None:
        raise HTTPException(status_code=404, detail=f"Market '{ticker}' not found or not analyzable")
    return {
        "recommendation": rec.to_dict(),
        "ai_enabled": pipeline.analyzer.available,
        "disclaimer": "Informational only — not financial advice.",
    }
