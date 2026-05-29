// Typed API client for the FastAPI backend (proxied at /api in dev).

export interface SideAnalysis {
  fair_probability: number;
  confidence: number;
  recommendation: string;
  reasoning: string[];
  current_events_summary: string;
  historical_analogs: string[];
  risks: string[];
}

export interface Recommendation {
  ticker: string;
  title: string;
  subtitle: string;
  category: string;
  close_time: string | null;
  implied_prob: number | null;
  side: string;
  entry_price: number | null;
  fair_prob: number | null;
  edge: number | null;
  expected_value: number | null;
  reward_risk: number | null;
  suggested_fraction: number | null;
  confidence: number | null;
  composite_score: number;
  summary: string;
  analysis: SideAnalysis | null;
}

export interface RecommendationsResponse {
  run_id: string;
  created_at: number;
  ai_enabled: boolean;
  market_count: number;
  analyzed_count: number;
  recommendations: Recommendation[];
  disclaimer: string;
}

export interface MarketSummary {
  ticker: string;
  title: string;
  subtitle: string;
  category: string;
  close_time: string | null;
  implied_prob: number | null;
  spread: number | null;
  liquidity_score: number;
  volume_24h: number;
  open_interest: number;
}

export interface TrackRecord {
  graded_count: number;
  hit_rate: number | null;
  avg_roi: number | null;
  brier_score: number | null;
  total_pnl_per_contract: number | null;
  picks: Array<{
    ticker: string;
    title: string;
    category: string;
    side: string;
    entry_price: number;
    fair_prob: number | null;
    confidence: number | null;
    outcome: string;
    won: boolean;
    pnl_per_contract: number;
    roi: number;
    created_at: number;
  }>;
}

export interface Status {
  ai_enabled: boolean;
  auto_refresh_enabled: boolean;
  refresh_interval_seconds: number;
  is_running: boolean;
  last_refresh_at: number | null;
  next_refresh_at: number | null;
  last_run_id: string | null;
  last_market_count: number | null;
  last_analyzed_count: number | null;
  last_error: string | null;
}

const BASE = "/api";

async function getJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) {
    const body = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${body}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  recommendations: (refresh = false) =>
    getJSON<RecommendationsResponse>(`/recommendations?refresh=${refresh}`),
  markets: (q = "", category = "") =>
    getJSON<{ count: number; markets: MarketSummary[] }>(
      `/markets?q=${encodeURIComponent(q)}&category=${encodeURIComponent(category)}`,
    ),
  marketAnalysis: (ticker: string, refresh = false) =>
    getJSON<{ recommendation: Recommendation; ai_enabled: boolean; disclaimer: string }>(
      `/markets/${encodeURIComponent(ticker)}/analysis?refresh=${refresh}`,
    ),
  trackRecord: () => getJSON<TrackRecord>(`/track-record`),
  status: () => getJSON<Status>(`/status`),
};
