"""Claude reasoning layer.

Uses the Anthropic Python SDK to deep-analyze a single market: it pulls current events via
the server-side `web_search` tool, weighs historical base rates, estimates a fair probability,
and returns a structured recommendation. Key API choices:

- Model `claude-opus-4-8` with **adaptive thinking** + `effort: high`.
- **Prompt caching** on the static system prompt (the per-market data goes in the user turn,
  after the cached prefix).
- Server-side **web_search** tool for current events. Because web-search results carry
  citations, the strict `output_config.format` structured-output mode is unavailable (it 400s
  with citations), so we instruct the model to emit a single JSON object and parse it.
- Handles `stop_reason == "pause_turn"` from the server-side tool loop by re-sending.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Optional

from ..config import Settings
from ..kalshi.models import Market
from .quant import QuantMetrics

try:  # the SDK is optional at import time so quant-only mode works without it
    import anthropic
except ImportError:  # pragma: no cover
    anthropic = None  # type: ignore


SYSTEM_PROMPT = """You are a rigorous, calibrated prediction-market analyst. You evaluate a \
single Kalshi market and estimate the TRUE probability that the YES outcome occurs, \
independent of the market's current price.

Your analytical process:
1. Read the market question and resolution context carefully. Be precise about exactly what \
resolves YES.
2. Use the web_search tool to gather CURRENT events and information relevant to this specific \
question. Prioritize recent, authoritative sources.
3. Reason about HISTORICAL BASE RATES: how often have similar situations resolved YES? Find \
the most relevant reference class.
4. Weigh quantitative signals provided to you (the market's implied probability, liquidity, \
recent price movement) but do not anchor to them — your job is an INDEPENDENT estimate.
5. Account for risks, uncertainty, and what could make you wrong. Stay calibrated: if you are \
genuinely uncertain, your probability should be near the market's, not at an extreme.

Output discipline:
- After your reasoning, output EXACTLY ONE JSON object and nothing after it.
- Do NOT wrap numbers in text; use plain decimals between 0 and 1 for probabilities.
- The JSON object MUST match this schema exactly:

{
  "fair_probability": <number 0..1, your independent probability the YES outcome occurs>,
  "confidence": <number 0..1, how confident you are in that estimate>,
  "recommendation": <"BUY_YES" | "BUY_NO" | "PASS">,
  "reasoning": [<short string>, ...],            // 2-5 concise bullet points
  "current_events_summary": <string>,            // what current information you found
  "historical_analogs": [<short string>, ...],   // relevant base rates / precedents
  "risks": [<short string>, ...]                 // what could make this wrong
}

Set "recommendation" to BUY_YES if you believe YES is meaningfully underpriced, BUY_NO if YES \
is meaningfully overpriced, and PASS if the market looks fairly priced or you lack an edge. \
The final position sizing is computed separately from your fair_probability — focus on getting \
the probability right and calibrated."""


@dataclass
class ClaudeAnalysis:
    fair_probability: float
    confidence: float
    recommendation: str
    reasoning: list[str]
    current_events_summary: str
    historical_analogs: list[str]
    risks: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "fair_probability": self.fair_probability,
            "confidence": self.confidence,
            "recommendation": self.recommendation,
            "reasoning": self.reasoning,
            "current_events_summary": self.current_events_summary,
            "historical_analogs": self.historical_analogs,
            "risks": self.risks,
        }


def _extract_json(text: str) -> Optional[dict[str, Any]]:
    """Pull the last JSON object out of the model's text response."""
    # Find balanced top-level {...} objects; take the last one.
    candidates: list[str] = []
    depth = 0
    start = -1
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
                if depth == 0 and start >= 0:
                    candidates.append(text[start : i + 1])
    for blob in reversed(candidates):
        try:
            return json.loads(blob)
        except json.JSONDecodeError:
            continue
    return None


def _coerce(raw: dict[str, Any]) -> Optional[ClaudeAnalysis]:
    try:
        fair = float(raw["fair_probability"])
    except (KeyError, TypeError, ValueError):
        return None
    fair = min(1.0, max(0.0, fair))
    conf = raw.get("confidence", 0.5)
    try:
        conf = min(1.0, max(0.0, float(conf)))
    except (TypeError, ValueError):
        conf = 0.5
    rec = str(raw.get("recommendation", "PASS")).upper()
    if rec not in ("BUY_YES", "BUY_NO", "PASS"):
        rec = "PASS"

    def _strlist(key: str) -> list[str]:
        val = raw.get(key, [])
        if isinstance(val, str):
            return [val]
        if isinstance(val, list):
            return [str(x) for x in val]
        return []

    return ClaudeAnalysis(
        fair_probability=fair,
        confidence=conf,
        recommendation=rec,
        reasoning=_strlist("reasoning"),
        current_events_summary=str(raw.get("current_events_summary", "")),
        historical_analogs=_strlist("historical_analogs"),
        risks=_strlist("risks"),
    )


def _build_user_prompt(market: Market, metrics: QuantMetrics) -> str:
    imp = metrics.implied_prob
    return (
        f"Analyze this Kalshi market.\n\n"
        f"Question/title: {market.title}\n"
        f"Specific outcome (YES): {market.subtitle or market.title}\n"
        f"Category: {market.category or 'unknown'}\n"
        f"Closes: {market.close_time or 'unknown'}\n\n"
        f"Current market data (quantitative signals — do not anchor to these):\n"
        f"- Market-implied probability of YES: {imp if imp is not None else 'n/a'}\n"
        f"- YES bid/ask: {market.yes_bid} / {market.yes_ask}\n"
        f"- NO bid/ask: {market.no_bid} / {market.no_ask}\n"
        f"- Last price: {market.last_price}; previous: {market.previous_price}\n"
        f"- 24h volume: {market.volume_24h}; open interest: {market.open_interest}\n"
        f"- Liquidity score (0-1): {metrics.liquidity_score}\n\n"
        f"Today's date context: use web_search for the latest relevant information. "
        f"Then provide your independent fair probability and the JSON object."
    )


class ClaudeAnalyzer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client: Optional[Any] = None
        if settings.ai_enabled and anthropic is not None:
            self._client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    @property
    def available(self) -> bool:
        return self._client is not None

    def _tools(self) -> list[dict[str, Any]]:
        if self.settings.enable_web_search:
            return [{"type": "web_search_20260209", "name": "web_search", "max_uses": 5}]
        return []

    async def analyze(self, market: Market, metrics: QuantMetrics) -> Optional[ClaudeAnalysis]:
        """Run the full reasoning pass for one market. Returns None if AI is unavailable."""
        if self._client is None:
            return None

        system = [
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ]
        messages: list[dict[str, Any]] = [
            {"role": "user", "content": _build_user_prompt(market, metrics)}
        ]
        tools = self._tools()

        # Server-side tools run a loop that may stop with pause_turn; re-send to continue.
        for _ in range(6):
            response = await self._client.messages.create(
                model=self.settings.claude_model,
                max_tokens=8000,
                thinking={"type": "adaptive"},
                output_config={"effort": "high"},
                system=system,
                tools=tools,
                messages=messages,
            )
            if response.stop_reason == "pause_turn":
                messages.append({"role": "assistant", "content": response.content})
                continue
            break

        text = "".join(
            block.text for block in response.content if getattr(block, "type", "") == "text"
        )
        raw = _extract_json(text)
        if raw is None:
            return None
        return _coerce(raw)
