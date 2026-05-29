"""Analysis pipeline orchestration.

fetch all open markets -> quant metrics -> pre-filter to candidates -> Claude deep analysis
(news + reasoning) -> recompute final scores from the AI's fair probability -> rank -> persist.
"""
from __future__ import annotations

import asyncio
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Optional

from ..config import Settings, get_settings
from ..kalshi.client import KalshiClient
from ..kalshi.models import Market
from ..store.db import Store
from . import quant
from .claude import ClaudeAnalyzer, ClaudeAnalysis
from .prefilter import select_candidates


@dataclass
class Recommendation:
    ticker: str
    title: str
    subtitle: str
    category: str
    close_time: Optional[str]
    implied_prob: Optional[float]
    side: str                      # YES / NO / PASS
    entry_price: Optional[float]
    fair_prob: Optional[float]
    edge: Optional[float]
    expected_value: Optional[float]
    reward_risk: Optional[float]
    suggested_fraction: Optional[float]
    confidence: Optional[float]
    composite_score: float
    summary: str
    analysis: Optional[dict[str, Any]] = None

    def to_dict(self) -> dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class PipelineResult:
    run_id: str
    created_at: float
    ai_enabled: bool
    market_count: int
    analyzed_count: int
    recommendations: list[Recommendation] = field(default_factory=list)


def _confidence_adjusted_score(metrics: quant.QuantMetrics, analysis: Optional[ClaudeAnalysis]) -> float:
    """Final ranking score: quant composite scaled by AI confidence (when available)."""
    base = metrics.composite_score
    if analysis is not None:
        return round(base * (0.3 + 0.7 * analysis.confidence), 5)
    return base


def _build_recommendation(
    market: Market, analysis: Optional[ClaudeAnalysis], settings: Settings
) -> Optional[Recommendation]:
    fair = analysis.fair_probability if analysis else None
    metrics = quant.compute_metrics(market, fair, kelly_fraction_cap=settings.kelly_fraction)
    best = metrics.best

    # Decide the side: prefer the AI's explicit call, but only when the math agrees it's +EV.
    side = "PASS"
    if best is not None and best.side in ("YES", "NO"):
        side = best.side
    if analysis is not None and analysis.recommendation == "PASS":
        side = "PASS"

    score = _confidence_adjusted_score(metrics, analysis)
    summary = ""
    if analysis and analysis.reasoning:
        summary = analysis.reasoning[0]
    elif analysis:
        summary = analysis.current_events_summary[:200]

    return Recommendation(
        ticker=market.ticker,
        title=market.title,
        subtitle=market.subtitle,
        category=market.category,
        close_time=market.close_time,
        implied_prob=metrics.implied_prob,
        side=side,
        entry_price=best.entry_price if best else None,
        fair_prob=fair,
        edge=best.edge if best else None,
        expected_value=best.expected_value if best else None,
        reward_risk=best.reward_risk if best else None,
        suggested_fraction=best.suggested_fraction if (best and side != "PASS") else None,
        confidence=analysis.confidence if analysis else None,
        composite_score=score,
        summary=summary,
        analysis=analysis.to_dict() if analysis else None,
    )


class AnalysisPipeline:
    def __init__(
        self,
        settings: Optional[Settings] = None,
        store: Optional[Store] = None,
        client: Optional[KalshiClient] = None,
        analyzer: Optional[ClaudeAnalyzer] = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.store = store or Store(self.settings.db_path)
        self.client = client or KalshiClient(self.settings)
        self.analyzer = analyzer or ClaudeAnalyzer(self.settings)
        self._last_result: Optional[PipelineResult] = None
        # cache of per-market analysis for on-demand detail requests
        self._analysis_cache: dict[str, Recommendation] = {}
        # serialize runs so a scheduled refresh and a manual one never overlap
        self._run_lock = asyncio.Lock()
        self._running = False
        self._last_error: Optional[str] = None

    @property
    def last_result(self) -> Optional[PipelineResult]:
        return self._last_result

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def last_error(self) -> Optional[str]:
        return self._last_error

    async def run(self) -> PipelineResult:
        async with self._run_lock:
            self._running = True
            try:
                result = await self._run_once()
                self._last_error = None
                return result
            except Exception as exc:  # surface but don't crash the scheduler loop
                self._last_error = f"{type(exc).__name__}: {exc}"
                raise
            finally:
                self._running = False

    async def _run_once(self) -> PipelineResult:
        run_id = uuid.uuid4().hex
        markets = await self.client.get_open_markets()
        candidates = select_candidates(markets, self.settings)

        recs: list[Recommendation] = []
        for cand in candidates:
            analysis = await self.analyzer.analyze(
                cand.market, quant.compute_metrics(cand.market, None)
            )
            rec = _build_recommendation(cand.market, analysis, self.settings)
            if rec is not None:
                recs.append(rec)
                self._analysis_cache[rec.ticker] = rec

        # Rank: positive-EV picks first, by confidence-adjusted score.
        recs.sort(key=lambda r: (r.side != "PASS", r.composite_score), reverse=True)

        result = PipelineResult(
            run_id=run_id,
            created_at=time.time(),
            ai_enabled=self.analyzer.available,
            market_count=len(markets),
            analyzed_count=len(candidates),
            recommendations=recs,
        )
        self._last_result = result

        # Persist run + recommendations (only actionable ones are worth tracking).
        self.store.record_run(run_id, len(markets), len(candidates), self.analyzer.available)
        actionable = [r.to_dict() for r in recs if r.side in ("YES", "NO")]
        if actionable:
            self.store.save_recommendations(run_id, actionable)
        return result

    async def analyze_ticker(self, ticker: str, *, use_cache: bool = True) -> Optional[Recommendation]:
        """On-demand full analysis for a single user-selected market."""
        if use_cache and ticker in self._analysis_cache:
            return self._analysis_cache[ticker]
        market = await self.client.get_market(ticker)
        if market is None:
            return None
        analysis = await self.analyzer.analyze(market, quant.compute_metrics(market, None))
        rec = _build_recommendation(market, analysis, self.settings)
        if rec is not None:
            self._analysis_cache[ticker] = rec
        return rec
