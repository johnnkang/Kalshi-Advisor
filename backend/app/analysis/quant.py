"""Deterministic quantitative engine.

Everything here is pure math on probabilities (0..1) so it is fully unit-testable with no
network. Prices from Kalshi are already probabilities: buying a YES contract at price `a`
costs `a` dollars and pays `1` dollar if the event happens.

Definitions for a side bought at ask price `a`, given our fair win-probability `p`:
  - edge   = p - a                  (positive = mispriced in our favor)
  - EV     = p*(1-a) - (1-p)*a = p - a   (expected profit per $1 staked... per contract)
  - reward = 1 - a                  (profit if we win)
  - risk   = a                      (loss if we lose; max loss per contract)
  - reward/risk = (1-a)/a
  - Kelly  = (p - a) / (1 - a)      (fraction of bankroll; = edge / reward)

We evaluate BOTH sides (YES at yes_ask, NO at no_ask) and pick whichever has the higher
positive expected value.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from math import log10
from typing import Literal, Optional

from ..kalshi.models import Market

Side = Literal["YES", "NO", "PASS"]


@dataclass
class SideEval:
    side: Side
    entry_price: float       # ask price paid (probability/dollars)
    fair_prob: float         # our estimated win probability for THIS side
    edge: float              # fair_prob - entry_price
    expected_value: float    # expected profit per contract ($)
    reward: float            # profit if win ($ per contract)
    risk: float              # loss if lose ($ per contract)
    reward_risk: float       # reward / risk
    kelly_fraction: float    # full Kelly (fraction of bankroll)
    suggested_fraction: float  # Kelly scaled by config + clamped


@dataclass
class QuantMetrics:
    ticker: str
    implied_prob: Optional[float]   # market's view (mid of yes bid/ask)
    spread: Optional[float]
    liquidity_score: float          # 0..1 confidence from volume/OI/liquidity
    best: Optional[SideEval]        # recommended side given fair_prob (None => no view)
    composite_score: float          # ranking score (higher = more attractive)

    def to_dict(self) -> dict:
        d = asdict(self)
        return d


def implied_probability(market: Market) -> Optional[float]:
    """Market-implied probability of YES = midpoint of yes bid/ask, else last price."""
    if market.yes_bid is not None and market.yes_ask is not None:
        return (market.yes_bid + market.yes_ask) / 2.0
    if market.last_price is not None:
        return market.last_price
    return None


def yes_spread(market: Market) -> Optional[float]:
    if market.yes_bid is not None and market.yes_ask is not None:
        return max(0.0, market.yes_ask - market.yes_bid)
    return None


def liquidity_score(market: Market) -> float:
    """Map volume / open interest / dollar liquidity into a 0..1 confidence multiplier.

    Uses a log scale so a market with ~1000 contracts of 24h volume approaches full score,
    while thin markets are heavily discounted. Tight spreads add a small bonus.
    """
    vol = max(market.volume_24h, market.volume, market.open_interest, 0.0)
    # log10(1000) == 3 -> score ~1.0
    vol_score = min(1.0, log10(vol + 1.0) / 3.0)

    liq = max(market.liquidity_dollars, 0.0)
    liq_score = min(1.0, log10(liq + 1.0) / 3.0)

    spread = yes_spread(market)
    spread_bonus = 0.0
    if spread is not None:
        # spread of 0 -> +0.1, spread >=0.1 -> 0
        spread_bonus = max(0.0, 0.1 * (1.0 - min(spread, 0.1) / 0.1))

    return min(1.0, 0.6 * vol_score + 0.3 * liq_score + spread_bonus)


def _kelly(fair_prob: float, ask: float) -> float:
    """Full-Kelly fraction for a contract bought at `ask` with win prob `fair_prob`."""
    if ask <= 0.0 or ask >= 1.0:
        return 0.0
    return (fair_prob - ask) / (1.0 - ask)


def evaluate_side(
    side: Literal["YES", "NO"],
    ask: Optional[float],
    fair_yes_prob: float,
    kelly_fraction_cap: float,
) -> Optional[SideEval]:
    """Build a SideEval for one side, or None if it isn't priced/tradeable."""
    if ask is None or ask <= 0.0 or ask >= 1.0:
        return None
    # Win probability for THIS side.
    p = fair_yes_prob if side == "YES" else (1.0 - fair_yes_prob)
    edge = p - ask
    reward = 1.0 - ask
    risk = ask
    full_kelly = _kelly(p, ask)
    suggested = max(0.0, full_kelly * kelly_fraction_cap)
    return SideEval(
        side=side,
        entry_price=round(ask, 4),
        fair_prob=round(p, 4),
        edge=round(edge, 4),
        expected_value=round(edge, 4),  # EV per contract == edge (in dollars)
        reward=round(reward, 4),
        risk=round(risk, 4),
        reward_risk=round(reward / risk, 3) if risk > 0 else 0.0,
        kelly_fraction=round(full_kelly, 4),
        suggested_fraction=round(suggested, 4),
    )


def compute_metrics(
    market: Market,
    fair_yes_prob: Optional[float],
    *,
    kelly_fraction_cap: float = 0.5,
) -> QuantMetrics:
    """Compute full metrics for a market.

    `fair_yes_prob` is our estimated probability of YES (e.g. from the AI layer). When it is
    None we have no independent view, so there is no recommended side — we still return market
    structure metrics (implied prob, spread, liquidity).
    """
    imp = implied_probability(market)
    spread = yes_spread(market)
    liq = liquidity_score(market)

    best: Optional[SideEval] = None
    composite = 0.0

    if fair_yes_prob is not None:
        candidates = [
            evaluate_side("YES", market.yes_ask, fair_yes_prob, kelly_fraction_cap),
            evaluate_side("NO", market.no_ask, fair_yes_prob, kelly_fraction_cap),
        ]
        priced = [c for c in candidates if c is not None]
        if priced:
            # Pick the side with the highest expected value.
            best = max(priced, key=lambda c: c.expected_value)
            if best.expected_value <= 0:
                # No positive-EV side: recommend PASS but keep the better side's numbers.
                best.side = "PASS"

    if best is not None and best.side != "PASS":
        # Reward attractive edge, scaled by how confident we are the market is liquid/real,
        # and penalize wide spreads (transaction cost).
        spread_penalty = (spread or 0.0)
        composite = max(0.0, best.expected_value) * (0.25 + 0.75 * liq) - 0.5 * spread_penalty

    return QuantMetrics(
        ticker=market.ticker,
        implied_prob=round(imp, 4) if imp is not None else None,
        spread=round(spread, 4) if spread is not None else None,
        liquidity_score=round(liq, 4),
        best=best,
        composite_score=round(composite, 5),
    )
