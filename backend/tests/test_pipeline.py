"""Pipeline + store tests with fakes — no network, deterministic."""
from __future__ import annotations

import pytest

from app.analysis.claude import ClaudeAnalysis
from app.analysis.pipeline import AnalysisPipeline
from app.config import Settings
from app.kalshi.models import Market
from app.store.db import Store
from app.store.tracker import compute_track_record


class FakeClient:
    def __init__(self, markets):
        self._markets = markets

    async def get_open_markets(self):
        return self._markets

    async def get_market(self, ticker):
        for m in self._markets:
            if m.ticker == ticker:
                return m
        return None

    async def aclose(self):
        pass


class FakeAnalyzer:
    """Returns a fixed fair probability per ticker."""

    available = True

    def __init__(self, fair_by_ticker):
        self.fair_by_ticker = fair_by_ticker

    async def analyze(self, market, metrics):
        fair = self.fair_by_ticker.get(market.ticker)
        if fair is None:
            return None
        rec = "BUY_YES" if fair > (metrics.implied_prob or 0.5) else "BUY_NO"
        return ClaudeAnalysis(
            fair_probability=fair,
            confidence=0.8,
            recommendation=rec,
            reasoning=[f"fair={fair}"],
            current_events_summary="test",
            historical_analogs=["base rate"],
            risks=["uncertainty"],
        )


def make_market(ticker, yes_bid, yes_ask, **kw):
    base = dict(
        ticker=ticker, title=f"Market {ticker}", status="active",
        yes_bid=yes_bid, yes_ask=yes_ask,
        no_bid=round(1 - yes_ask, 4), no_ask=round(1 - yes_bid, 4),
        volume_24h=1000.0, open_interest=1000.0, liquidity_dollars=500.0,
        last_price=round((yes_bid + yes_ask) / 2, 4),
    )
    base.update(kw)
    return Market(**base)


def make_pipeline(tmp_path, markets, fair_by_ticker):
    settings = Settings(db_path=str(tmp_path / "test.db"), deep_analysis_count=10)
    store = Store(settings.db_path)
    pipeline = AnalysisPipeline(
        settings=settings,
        store=store,
        client=FakeClient(markets),
        analyzer=FakeAnalyzer(fair_by_ticker),
    )
    return pipeline, store


@pytest.mark.asyncio
async def test_pipeline_ranks_actionable_first(tmp_path):
    markets = [
        make_market("A", 0.40, 0.42),   # we'll say fair 0.60 -> BUY YES, big edge
        make_market("B", 0.50, 0.52),   # fair 0.51 -> roughly fair -> small/none
        make_market("C", 0.30, 0.32),   # fair 0.30 -> overpriced -> BUY NO
    ]
    fair = {"A": 0.60, "B": 0.51, "C": 0.30}
    pipeline, store = make_pipeline(tmp_path, markets, fair)

    result = await pipeline.run()
    assert result.market_count == 3
    assert result.analyzed_count == 3
    assert result.ai_enabled is True

    # Top recommendation should be an actionable, high-edge pick (A).
    top = result.recommendations[0]
    assert top.side in ("YES", "NO")
    assert result.recommendations[0].composite_score >= result.recommendations[-1].composite_score


@pytest.mark.asyncio
async def test_pipeline_persists_actionable_recs(tmp_path):
    markets = [make_market("A", 0.40, 0.42)]
    pipeline, store = make_pipeline(tmp_path, markets, {"A": 0.70})
    await pipeline.run()
    tickers = store.distinct_recommended_tickers()
    assert "A" in tickers


@pytest.mark.asyncio
async def test_analyze_ticker_on_demand(tmp_path):
    markets = [make_market("Z", 0.20, 0.22)]
    pipeline, _ = make_pipeline(tmp_path, markets, {"Z": 0.45})
    rec = await pipeline.analyze_ticker("Z")
    assert rec is not None
    assert rec.fair_prob == 0.45
    assert rec.side == "YES"  # 0.45 fair vs 0.22 ask -> YES underpriced


def test_track_record_scoring(tmp_path):
    store = Store(str(tmp_path / "tr.db"))
    # One winning YES pick bought at 0.40, settled YES.
    store.save_recommendations(
        "run1",
        [
            {
                "ticker": "WIN", "title": "t", "category": "c", "side": "YES",
                "entry_price": 0.40, "fair_prob": 0.65, "confidence": 0.8,
                "implied_prob": 0.42, "edge": 0.25, "expected_value": 0.25,
                "reward_risk": 1.5, "suggested_fraction": 0.2, "composite_score": 0.1,
                "summary": "s", "analysis": None, "close_time": None,
            }
        ],
    )
    store.upsert_outcome("WIN", "yes")
    tr = compute_track_record(store)
    assert tr["graded_count"] == 1
    assert tr["hit_rate"] == 1.0
    # P&L per contract = 1 - 0.40 = 0.60
    assert tr["picks"][0]["pnl_per_contract"] == pytest.approx(0.60)
    # Brier = (0.65 - 1)^2 = 0.1225
    assert tr["brier_score"] == pytest.approx(0.1225, abs=1e-4)
