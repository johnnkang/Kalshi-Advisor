"""Unit tests for the deterministic quant engine — no network, hand-computed cases."""
from __future__ import annotations

import math

import pytest

from app.analysis import quant
from app.kalshi.models import Market


def make_market(**kw) -> Market:
    base = dict(ticker="TEST-1", title="Test market", status="active")
    base.update(kw)
    return Market(**base)


def test_implied_probability_is_midpoint():
    m = make_market(yes_bid=0.40, yes_ask=0.44)
    assert quant.implied_probability(m) == pytest.approx(0.42)


def test_implied_probability_falls_back_to_last_price():
    m = make_market(last_price=0.31)
    assert quant.implied_probability(m) == pytest.approx(0.31)


def test_spread():
    m = make_market(yes_bid=0.40, yes_ask=0.44)
    assert quant.yes_spread(m) == pytest.approx(0.04)


def test_evaluate_side_yes_positive_edge():
    # Buy YES at 0.40, we think true prob is 0.55.
    s = quant.evaluate_side("YES", 0.40, fair_yes_prob=0.55, kelly_fraction_cap=0.5)
    assert s is not None
    assert s.edge == pytest.approx(0.15)            # 0.55 - 0.40
    assert s.expected_value == pytest.approx(0.15)  # EV per contract
    assert s.reward == pytest.approx(0.60)          # 1 - 0.40
    assert s.risk == pytest.approx(0.40)
    assert s.reward_risk == pytest.approx(1.5, abs=1e-3)  # 0.60/0.40
    # Kelly = (p - a)/(1 - a) = 0.15/0.60 = 0.25 ; half-kelly = 0.125
    assert s.kelly_fraction == pytest.approx(0.25, abs=1e-3)
    assert s.suggested_fraction == pytest.approx(0.125, abs=1e-3)


def test_evaluate_side_no_uses_complement():
    # fair YES prob 0.30 -> fair NO prob 0.70; buy NO at 0.55.
    s = quant.evaluate_side("NO", 0.55, fair_yes_prob=0.30, kelly_fraction_cap=0.5)
    assert s is not None
    assert s.fair_prob == pytest.approx(0.70)
    assert s.edge == pytest.approx(0.15)  # 0.70 - 0.55


def test_evaluate_side_rejects_degenerate_prices():
    assert quant.evaluate_side("YES", 0.0, 0.5, 0.5) is None
    assert quant.evaluate_side("YES", 1.0, 0.5, 0.5) is None
    assert quant.evaluate_side("YES", None, 0.5, 0.5) is None


def test_compute_metrics_picks_higher_ev_side():
    # Market fairly priced for YES at 0.50 ask, but we think YES prob is only 0.30,
    # so NO at 0.52 should be the better (positive-EV) side.
    m = make_market(yes_bid=0.48, yes_ask=0.50, no_bid=0.50, no_ask=0.52, volume_24h=1000)
    metrics = quant.compute_metrics(m, fair_yes_prob=0.30, kelly_fraction_cap=0.5)
    assert metrics.best is not None
    assert metrics.best.side == "NO"
    assert metrics.best.expected_value > 0


def test_compute_metrics_pass_when_no_positive_edge():
    # We agree with the market: fair prob == price, both sides have negative EV after ask.
    m = make_market(yes_bid=0.49, yes_ask=0.50, no_bid=0.49, no_ask=0.50, volume_24h=1000)
    metrics = quant.compute_metrics(m, fair_yes_prob=0.50, kelly_fraction_cap=0.5)
    assert metrics.best is not None
    assert metrics.best.side == "PASS"
    assert metrics.composite_score == 0.0


def test_compute_metrics_no_view_returns_structure_only():
    m = make_market(yes_bid=0.40, yes_ask=0.44, volume_24h=500)
    metrics = quant.compute_metrics(m, fair_yes_prob=None)
    assert metrics.best is None
    assert metrics.implied_prob == pytest.approx(0.42)
    assert 0.0 <= metrics.liquidity_score <= 1.0


def test_liquidity_score_monotonic_in_volume():
    thin = make_market(volume_24h=5)
    thick = make_market(volume_24h=5000)
    assert quant.liquidity_score(thick) > quant.liquidity_score(thin)
    assert 0.0 <= quant.liquidity_score(thin) <= 1.0
    assert 0.0 <= quant.liquidity_score(thick) <= 1.0


def test_composite_score_higher_for_more_liquid_same_edge():
    thin = make_market(yes_ask=0.40, no_ask=0.62, volume_24h=10)
    thick = make_market(yes_ask=0.40, no_ask=0.62, volume_24h=5000)
    m_thin = quant.compute_metrics(thin, fair_yes_prob=0.55)
    m_thick = quant.compute_metrics(thick, fair_yes_prob=0.55)
    assert m_thick.composite_score > m_thin.composite_score
