---
name: Quant Desk for Kalshi
description: A research-terminal interface that turns live Kalshi market data into reasoned investment recommendations.
colors:
  signal-amber: "#f0b545"
  signal-amber-bright: "#ffcf6b"
  affirm-emerald: "#36c890"
  negate-rose: "#f15f6e"
  terminal-ink: "#0a0b0e"
  ink-raised: "#0d0f14"
  slate-panel: "#13161d"
  slate-panel-raised: "#181c25"
  paper-white: "#edeef2"
  muted-steel: "#8a909d"
  faint-slate: "#7e8694"
  hairline: "#ffffff12"
  hairline-strong: "#ffffff1f"
typography:
  display:
    fontFamily: "Fraunces, Georgia, serif"
    fontSize: "34px"
    fontWeight: 600
    lineHeight: 1.05
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Fraunces, Georgia, serif"
    fontSize: "24px"
    fontWeight: 600
    lineHeight: 1.25
  body:
    fontFamily: "Spline Sans, system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Spline Sans, system-ui, sans-serif"
    fontSize: "11px"
    fontWeight: 600
    letterSpacing: "0.06em"
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "13px"
    fontWeight: 500
    fontFeature: "tnum 1, zero 1"
rounded:
  sm: "9px"
  md: "14px"
  pill: "999px"
spacing:
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "40px"
components:
  button-primary:
    backgroundColor: "{colors.signal-amber}"
    textColor: "{colors.terminal-ink}"
    rounded: "10px"
    padding: "10px 16px"
  button-primary-hover:
    backgroundColor: "{colors.signal-amber-bright}"
    textColor: "{colors.terminal-ink}"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.signal-amber}"
    rounded: "10px"
    padding: "10px 16px"
  card-pick:
    backgroundColor: "{colors.slate-panel}"
    textColor: "{colors.paper-white}"
    rounded: "{rounded.md}"
    padding: "16px 17px"
  input-search:
    backgroundColor: "{colors.slate-panel}"
    textColor: "{colors.paper-white}"
    rounded: "11px"
    padding: "12px 15px"
  chip:
    backgroundColor: "{colors.slate-panel-raised}"
    textColor: "{colors.muted-steel}"
    rounded: "{rounded.pill}"
    padding: "3px 9px"
  sidebadge-yes:
    textColor: "{colors.affirm-emerald}"
    rounded: "7px"
    padding: "5px 10px"
  sidebadge-no:
    textColor: "{colors.negate-rose}"
    rounded: "7px"
    padding: "5px 10px"
  nav-item-active:
    backgroundColor: "{colors.signal-amber}"
    textColor: "{colors.paper-white}"
    rounded: "{rounded.sm}"
---

# Design System: Quant Desk for Kalshi

## 1. Overview

**Creative North Star: "The Research Terminal"**

Quant Desk reads like a quant analyst's research station, not a betting app. The surface is
near-black terminal ink, broken only by hairline rules and a single amber signal that marks
where attention or action belongs. Editorial serif headlines (Fraunces) sit above dense,
monospaced data so the page reads as considered analysis: a headline states the question,
the figures answer it. Every number, price, and probability is tabular monospace, aligned for
instant comparison. The mood is composed and candid: confident enough to say "buy YES," and
honest enough to say "no edge, pass."

This system serves a numerate user who distrusts a sales pitch, so it rejects two things
outright. It is not **casino / gambling hype**: no flashing odds, neon "win big," rocket
motifs, or slot-machine energy; risk and the "not financial advice" reality are stated, never
buried. And it is not a **generic SaaS dashboard**: no cookie-cutter blue-and-white, no
endless identical icon-card grids, no Bootstrap-starter neutrality. Density is welcome where
it earns its place, but it stays legible and breathable, terminal rigor without Bloomberg
overload.

**Key Characteristics:**
- Near-black ink canvas with tonal-layered panels and hairline borders, no heavy chrome.
- One amber signal accent; emerald and rose strictly semantic (YES/NO, win/loss).
- Serif headlines paired with a clean sans body and monospaced, tabular data.
- Flat at rest; depth and glow appear only on hover, action, or the live-status pulse.

## 2. Colors

A restrained dark palette: a deep ink ground, four tonal slate layers, and exactly one
chromatic signal, with two semantic colors held in reserve for market direction.

### Primary
- **Signal Amber** (#f0b545): The single accent. Primary buttons, the active nav rail, the
  current search selection, edge highlights, focus rings, and the brand mark. It marks action
  and attention, nothing else.
- **Signal Amber (Bright)** (#ffcf6b): The top stop of the button/brand gradient and primary
  button hover. A hair warmer and lighter than base amber for lift.

### Secondary
- **Affirm Emerald** (#36c890): Reserved for YES / positive outcomes, positive edge, ROI,
  and WON. Never decorative.
- **Negate Rose** (#f15f6e): Reserved for NO / negative outcomes, negative edge, LOST, and
  errors. Never decorative.

### Neutral
- **Terminal Ink** (#0a0b0e): The application background, the deepest plane.
- **Ink (Raised)** (#0d0f14): Sidebar ground and the lower stop of card gradients.
- **Slate Panel** (#13161d): Default card, input, and table-row surface.
- **Slate Panel (Raised)** (#181c25): Nested surfaces, table headers, chips, hover rows.
- **Paper White** (#edeef2): Primary text and key data values.
- **Muted Steel** (#8a909d): Secondary text, labels, summaries. Cleared for AA on slate.
- **Faint Slate** (#7e8694): Tertiary text, tickers, micro-labels, idle status dot. Tuned to
  clear WCAG AA (≥4.5:1) on the panel surfaces.
- **Hairline** (#ffffff12) / **Hairline (Strong)** (#ffffff1f): Borders and dividers; the
  primary way structure is drawn, in place of shadows.

### Named Rules
**The One Signal Rule.** Amber means action or attention only: primary buttons, the active
nav rail, current selection, edge values, focus. It never fills a surface or decorates a
panel. Its scarcity is what makes it read as signal.

**The Semantic-With-Text Rule.** Emerald and rose never carry meaning by color alone. They
always accompany a text label (BUY YES, BUY NO, WON, LOST), so the interface is legible to
color-blind users and in grayscale.

## 3. Typography

**Display Font:** Fraunces (with Georgia, serif fallback)
**Body Font:** Spline Sans (with system-ui fallback)
**Label/Mono Font:** JetBrains Mono (with ui-monospace fallback)

**Character:** A high-contrast pairing on a real contrast axis: a characterful optical serif
for headlines against a clean, slightly technical sans for body, with an engineered monospace
carrying all data. The serif gives the page editorial authority; the mono makes it read as a
terminal.

### Hierarchy
- **Display** (Fraunces 600, 34px, line-height 1.05, -0.01em): Page titles only (the `<h1>`
  on each surface).
- **Headline** (Fraunces 600, 24px, line-height 1.25): The selected market title on the
  analysis surface; empty-state headings step down to ~21px.
- **Body** (Spline Sans 400, 15px, line-height 1.5): Default UI text and prose. Cap prose at
  65–75ch; data and compact UI may run denser.
- **Label** (Spline Sans 600, 11px, +0.06em, uppercase): Functional micro-labels only, stat
  captions, table headers, metric names. Never full sentences.
- **Mono** (JetBrains Mono 500, tabular figures): Every probability, price, metric, ticker,
  and result. Tabular + slashed-zero so columns align and values compare.

### Named Rules
**The Numbers-Are-Mono Rule.** Any figure a user might compare, a percentage, dollar amount,
edge, ROI, ticker, is set in JetBrains Mono with tabular figures. Data is never set in the
body sans, and prose is never set in mono.

**The Serif-Headlines-Only Rule.** Fraunces appears only at headline scale. It is forbidden
in labels, buttons, chips, data, and anything ≤16px. Hierarchy below the headline comes from
sans weight and size, not from the serif.

## 4. Elevation

The system is flat by default and conveys depth through tonal layering, not ambient shadow.
Four stacked neutrals (Terminal Ink → Ink Raised → Slate Panel → Slate Panel Raised) plus
hairline borders establish every plane. Shadow is used sparingly and only as a response to
state or as brand identity; there are no resting drop-shadows on idle cards.

### Shadow Vocabulary
- **Hover lift** (`box-shadow: 0 14px 40px -18px rgba(0,0,0,0.7)`): Applied to a pick card
  only on hover, alongside a 2px upward translate and a border brightening to Hairline Strong.
- **Amber glow** (`box-shadow: 0 8px 22px -10px rgba(240,181,69,0.65)`): The primary button
  and brand mark carry a soft amber cast as identity; the button intensifies it on hover.
- **Status pulse** (animated `box-shadow` ring on the live dot): A slow emerald ring that
  signals the AI engine is online. Disabled under reduced motion.

### Named Rules
**The Flat-By-Default Rule.** Surfaces are flat, hairline-bordered planes at rest. Depth
appears only as a response to interaction (hover lift) or as the deliberate amber identity
glow. If a card is sitting still and casting a shadow, the shadow is wrong.

## 5. Components

### Buttons
- **Shape:** Softly rounded (10px), never pill, never square.
- **Primary:** A vertical Signal Amber gradient (bright → base) with Terminal Ink text and a
  soft amber glow; padding 10px 16px; weight 600. Used for the single primary action on a
  surface ("Refresh analysis").
- **Hover / Focus:** Brightness lifts ~5% and the glow expands; `:active` nudges down 1px.
  Disabled desaturates and drops the glow.
- **Ghost:** Transparent with a Hairline-Strong border and amber text; on hover the border
  goes amber and the fill becomes the faint amber tint. Used for secondary actions
  ("Re-run analysis").

### Chips
- **Style:** Slate Panel Raised fill, Muted Steel text, hairline border, pill radius, 11px.
- **Use:** Category tags and inline metadata. Quiet by default; never colored for emphasis.

### Cards (Pick Card)
- **Corner Style:** 14px (`rounded.md`).
- **Background:** A subtle vertical gradient from Slate Panel to Ink Raised, hairline border.
- **Shadow Strategy:** None at rest; hover lift only (see Elevation).
- **Internal Padding:** 16–17px.
- **Composition:** Ticker (mono, faint) + category chip on top; the side badge and a large
  monospaced "+X.X pts edge" hero figure; the market question; paired Market/Fair probability
  bars; a four-up monospaced metric row above a hairline; a clamped 3-line summary. Cards
  reveal with a short staggered rise on load (≤12 items), suppressed under reduced motion.

### Inputs (Search)
- **Style:** Slate Panel fill, hairline border, 11px radius, Spline Sans 14px, Faint Slate
  placeholder.
- **Focus:** Border shifts to translucent amber and a 3px amber tint focus ring appears.
  Never a default browser outline.

### Navigation (Sidebar)
- **Style:** A fixed 256px left rail on Ink Raised with a faint amber glow behind the brand.
  Items are Spline Sans 500 with a stroke icon. Default text is Muted Steel.
- **States:** Hover lightens text and adds a faint fill. Active sets Paper White text on a
  faint amber tint, turns the icon amber, and slides in a 3px amber **rail** at the left edge
  (the active indicator). On <860px the sidebar collapses to a horizontal top strip and the
  rail/meta hide.

### Engine Status Panel (signature)
A bordered panel pinned to the sidebar foot showing the live pipeline state: a pulsing
emerald dot when the AI engine is online (idle Faint Slate when off), the engine label, and a
three-column monospaced mini-table (Scanned / Analyzed / Refreshed-ago) that polls every 15s.
It makes the backend's freshness legible without a page action.

### Probability Bar (signature)
A labeled three-part row: a sans name, a slim 7px track with an amber fill, and a right-
aligned monospaced percentage. Market and Fair values stack as two bars so the mispricing gap
is read at a glance. The fill eases with an ease-out-expo curve, instant under reduced motion.

## 6. Do's and Don'ts

### Do:
- **Do** keep Signal Amber (#f0b545) on ≤10% of any screen, action and attention only. Its
  rarity is the point.
- **Do** set every comparable figure in JetBrains Mono with tabular figures so columns align.
- **Do** pair Affirm Emerald / Negate Rose with a text label every time (BUY YES, WON), never
  color alone.
- **Do** draw structure with hairline borders and tonal layering; keep surfaces flat at rest.
- **Do** surface uncertainty honestly: confidence scores, explicit PASS verdicts, the
  "not financial advice" line and risk of total loss.
- **Do** honor `prefers-reduced-motion`: card reveals fall back to their visible end-state,
  the status pulse and bar transitions are disabled.

### Don't:
- **Don't** drift toward **casino / gambling hype**: no flashing odds, neon "win big," rocket
  or moon motifs, or slot-machine animation. This is analysis, not a betting slip.
- **Don't** fall into the **generic SaaS dashboard** look: no cookie-cutter blue-and-white,
  no endless identical icon-card grids, no Bootstrap-starter neutrality.
- **Don't** use Signal Amber as a fill or decoration on non-interactive surfaces.
- **Don't** set data or labels in Fraunces, or body prose in mono.
- **Don't** add resting drop-shadows to idle cards; depth is a hover/action response only.
- **Don't** use full-saturation emerald or rose on inactive or decorative elements; they are
  semantic signals, not mood.
