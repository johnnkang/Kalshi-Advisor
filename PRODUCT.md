# Product

## Register

product

## Users

Data-savvy individual investors who already understand probability, expected value,
risk/reward, and position sizing. They come to evaluate Kalshi prediction markets and decide
where (if anywhere) to put money. Their context is focused and analytical: they want signal
density and rigor, they read the numbers, and they distrust anything that feels like a sales
pitch. The job to be done is "show me where the market is mispriced, why, and how much to
risk" — and, just as often, "tell me when there's no edge so I don't trade."

## Product Purpose

Quant Desk for Kalshi reads public, live Kalshi market data and turns it into ranked,
reasoned investment recommendations. A quantitative engine computes implied probability,
edge, expected value, reward/risk, and Kelly sizing; an AI layer estimates a fair probability
from current events and historical base rates. Three surfaces: **Best Picks** (global ranked
recommendations), **Market Analysis** (deep-dive on any user-selected market), and **Track
Record** (how past picks actually resolved). It is informational only — it never places
trades. Success looks like a numerate user trusting the desk enough to act on its picks (or
to stand down) because the reasoning and the track record hold up.

## Brand Personality

Sharp, analytical, refined. The voice is a research desk, not a tipster: precise, calibrated,
quietly confident. It states edges plainly, shows its work, and is comfortable saying "no
edge — pass." Three words: **rigorous, candid, composed.** Emotional goal: earned trust. The
user should feel they're reading a disciplined analyst's notes, not a betting slip.

## Anti-references

- **Casino / gambling hype.** No flashing odds, neon "WIN BIG," slot-machine energy,
  rocket/moon motifs, or anything that frames this as betting rather than analysis. Risk and
  the "not financial advice" reality are surfaced honestly, never buried under hype.
- **Generic SaaS dashboard.** Avoid the cookie-cutter blue-and-white, icon-card-grid,
  admin-panel template. The interface should read as a purpose-built financial research tool
  with its own point of view, not a Bootstrap starter.

## Design Principles

1. **Calibrated honesty over false confidence.** Always surface uncertainty — confidence
   scores, explicit PASS verdicts, the risk of total loss. Never imply a sure thing. This is
   the antidote to the casino framing.
2. **Show the reasoning, not just the verdict.** Every recommendation traces back to its
   inputs: edge, EV, base rates, current events, risks. A user can always answer "why this?"
3. **Numbers are first-class citizens.** Probabilities, prices, and metrics are tabular,
   aligned, and monospaced so they can be scanned and compared at a glance. The data is the
   hero, not decoration around it.
4. **Signal density without clutter.** Serve a numerate user dense, comparable information,
   but keep it legible and breathable — terminal rigor, not Bloomberg overload.
5. **Quiet authority.** Trust is earned through precision and restraint, not loud color or
   motion. When in doubt, calmer and clearer.

## Accessibility & Inclusion

Target **WCAG 2.1 AA**: body text ≥ 4.5:1 contrast, large text ≥ 3:1; never rely on color
alone — YES/NO and WON/LOST always carry a text label alongside the green/rose semantic.
Honor `prefers-reduced-motion` for the card reveals, status pulse, and bar transitions
(crossfade or instant fallback). Ensure full keyboard navigation and visible focus states for
the nav, search, and result lists. Numeric data uses tabular figures for alignment.
