# Kalshi Market Analyzer & Investment Advisor

**Live:** https://quant-desk-kalshi.onrender.com (quant-only; free Render plan sleeps when idle)

A web app that reads **public Kalshi prediction-market data** (no login, no real-money
trading), runs each promising market through a quantitative + AI analytical pipeline, and
surfaces the **best investment options** — defined as good risk/reward tradeoff, higher
likelihood, and backed by the full analysis.

> ⚠️ **Informational only — not financial advice.** This app does not place trades and
> cannot guarantee outcomes. Prediction markets carry risk of total loss.

## What it does

1. **Fetches** every open Kalshi market (odds, volume, liquidity, recent price history) via
   the public REST API.
2. **Quantitative engine** computes deterministic metrics per market: implied probability,
   spread, liquidity/confidence, edge, expected value, risk/reward, Kelly position size.
3. **Pre-filter** screens all markets down to the top candidates worth deep analysis (keeps
   AI cost low).
4. **Claude reasoning layer** deep-analyzes candidates: pulls **current events** via live web
   search, weighs **historical base rates**, estimates a fair probability, flags risks, and
   returns a structured BUY_YES / BUY_NO / PASS recommendation with confidence.
5. **Ranks** everything by a confidence-adjusted, risk-aware score.
6. **Tracks** past recommendations against real outcomes (hit rate, ROI, calibration).

## App sections

- **Dashboard (Best Picks)** — ranked recommendations across all market categories.
- **Market Analysis** — open any market for its best investment options + full reasoning.
- **Track Record** — how past recommendations actually turned out.

## Architecture

- `backend/` — Python **FastAPI**. Read-only Kalshi client, quant engine, pipeline, Claude
  analyzer, SQLite store.
- `frontend/` — **React + Vite + TypeScript** SPA.

## Setup

### Prerequisites
- Python 3.12+
- Node.js 18+ (LTS)

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env           # then edit .env and set ANTHROPIC_API_KEY
uvicorn app.main:app --reload
```
Backend runs at http://localhost:8000 (docs at /docs).

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at http://localhost:5173 and proxies API calls to the backend.

## Configuration (`backend/.env`)

| Variable | Default | Purpose |
|---|---|---|
| `ANTHROPIC_API_KEY` | _(required for AI)_ | Enables the Claude reasoning layer. Without it, the app runs quant-only. |
| `CLAUDE_MODEL` | `claude-opus-4-8` | Model used for deep analysis. |
| `DEEP_ANALYSIS_COUNT` | `20` | How many top candidates get full AI analysis per refresh. |
| `ENABLE_WEB_SEARCH` | `true` | Let Claude pull current events via web search during analysis. |
| `REFRESH_INTERVAL_SECONDS` | `900` | Background pipeline refresh cadence. |

## Background auto-refresh

On startup the backend runs the analysis pipeline once, then re-runs it every
`REFRESH_INTERVAL_SECONDS` (default 900s / 15 min) and re-checks settled outcomes. Set the
interval to `0` to disable. Runs are serialized (a scheduled and a manual refresh never
overlap). Check scheduler state any time at **`GET /api/status`**:

```json
{ "auto_refresh_enabled": true, "refresh_interval_seconds": 900,
  "last_refresh_at": ..., "next_refresh_at": ..., "last_run_id": "...", "last_error": null }
```

## Deployment (Render)

In production the app runs as a **single Docker web service**: FastAPI serves the built SPA
at `/` and mounts the API under `/api`, so there's one origin and no CORS. A multi-stage
`Dockerfile` builds the frontend with Node and serves it from the Python runtime; `render.yaml`
is a ready Render Blueprint.

1. Push this repo to GitHub.
2. In Render → **New → Blueprint**, select the repo. Render reads `render.yaml` and creates the
   `quant-desk-kalshi` web service (free plan, health check at `/api/health`).
3. Deploy. The app is live at the assigned `*.onrender.com` URL — quant-only by default.

**Enable the AI layer later (no redeploy/code change):** add `ANTHROPIC_API_KEY` as a secret
env var in the Render dashboard; the next refresh produces fair-value estimates and picks.

**Persist Track Record history (optional):** the free plan has no disk, so the SQLite DB resets
on each deploy. To keep settled-pick history, upgrade to a paid plan, uncomment the `disk:`
block in `render.yaml`, and set `DB_PATH=/data/kalshi_advisor.db`.

> Heads-up: the free plan sleeps after inactivity, pausing background refreshes until the next
> request wakes it.

### Run the production image locally
```bash
docker build -t quant-desk .
docker run -p 8000:8000 quant-desk      # http://localhost:8000
```

## Tests
```bash
cd backend
pytest
```

## Notes / scope
- Read-only: no Kalshi credentials, no order placement, no real funds.
- Kalshi public API base: `https://api.elections.kalshi.com/trade-api/v2`.
- Recommendations are informational and clearly labeled as such in the UI.
