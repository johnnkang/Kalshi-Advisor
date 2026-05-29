import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api, MarketSummary, Recommendation } from "../api/client";
import { ErrorState, Loading, PageHeader, ProbabilityBar, SideBadge, Stat, StatStrip } from "../components/common";

function Search({ active }: { active?: string }) {
  const [q, setQ] = useState("");
  const [results, setResults] = useState<MarketSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);
  const nav = useNavigate();

  async function run(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    try {
      const r = await api.markets(q);
      setResults(r.markets);
      setSearched(true);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="search">
      <form onSubmit={run}>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search markets…"
          aria-label="Search markets"
        />
        <button className="btn" type="submit" disabled={loading}>
          {loading ? "…" : "Go"}
        </button>
      </form>
      {results.length > 0 && (
        <ul className="search-results">
          {results.map((m) => (
            <li
              key={m.ticker}
              className={m.ticker === active ? "active" : ""}
              role="button"
              tabIndex={0}
              aria-current={m.ticker === active ? "true" : undefined}
              onClick={() => nav(`/market/${encodeURIComponent(m.ticker)}`)}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  nav(`/market/${encodeURIComponent(m.ticker)}`);
                }
              }}
            >
              <div className="sr-main">
                <span className="sr-title">{m.title}</span>
                {m.subtitle && m.subtitle !== m.title && <span className="sr-sub">{m.subtitle}</span>}
              </div>
              <span className="sr-prob mono">
                {m.implied_prob == null ? "" : `${Math.round(m.implied_prob * 100)}%`}
              </span>
            </li>
          ))}
        </ul>
      )}
      {searched && !loading && results.length === 0 && (
        <div className="search-empty">No open markets matched “{q}”.</div>
      )}
    </div>
  );
}

function Analysis({ rec }: { rec: Recommendation }) {
  return (
    <article className="detail">
      <div className="detail-top">
        <span className="ticker mono">{rec.ticker}</span>
        {rec.category && <span className="chip">{rec.category}</span>}
      </div>
      <div className="detail-headline">
        <h2>{rec.subtitle && rec.subtitle !== rec.title ? rec.subtitle : rec.title}</h2>
        <SideBadge side={rec.side} large />
      </div>
      {rec.subtitle && rec.subtitle !== rec.title && <p className="detail-ctx">{rec.title}</p>}

      <div className="detail-bars">
        <ProbabilityBar value={rec.implied_prob} label="Market price" />
        <ProbabilityBar value={rec.fair_prob} label="Fair value (AI)" />
      </div>

      <StatStrip>
        <Stat
          label="Edge"
          value={rec.edge == null ? "—" : `${rec.edge > 0 ? "+" : ""}${(rec.edge * 100).toFixed(1)} pts`}
          tone={rec.edge != null ? (rec.edge > 0 ? "pos" : "neg") : undefined}
        />
        <Stat label="Expected value" value={rec.expected_value == null ? "—" : `$${rec.expected_value.toFixed(3)}`} />
        <Stat label="Reward / risk" value={rec.reward_risk == null ? "—" : `${rec.reward_risk}×`} />
        <Stat label="Entry" value={rec.entry_price == null ? "—" : `$${rec.entry_price.toFixed(2)}`} />
        <Stat label="Size (½-Kelly)" value={rec.suggested_fraction == null ? "—" : `${(rec.suggested_fraction * 100).toFixed(1)}%`} />
        <Stat label="Confidence" value={rec.confidence == null ? "—" : `${(rec.confidence * 100).toFixed(0)}%`} />
      </StatStrip>

      {rec.analysis ? (
        <div className="analysis">
          <Section title="Reasoning" items={rec.analysis.reasoning} />
          {rec.analysis.current_events_summary && (
            <div className="acard">
              <h4>Current events</h4>
              <p>{rec.analysis.current_events_summary}</p>
            </div>
          )}
          <Section title="Historical analogs & base rates" items={rec.analysis.historical_analogs} />
          <Section title="Risks" items={rec.analysis.risks} tone="warn" />
        </div>
      ) : (
        <div className="acard muted-card">
          The AI analysis layer is off, so this shows the market's live quantitative metrics only. Add
          <code> ANTHROPIC_API_KEY</code> to enable fair-value estimation, reasoning, and a recommendation.
        </div>
      )}
    </article>
  );
}

export default function MarketDetail() {
  const { ticker } = useParams();
  const [rec, setRec] = useState<Recommendation | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function load(refresh = false) {
    if (!ticker) return;
    setLoading(true);
    setError(null);
    try {
      const r = await api.marketAnalysis(ticker, refresh);
      setRec(r.recommendation);
    } catch (e) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setRec(null);
    if (ticker) load(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [ticker]);

  return (
    <div>
      <PageHeader
        title="Market Analysis"
        subtitle="Search any open market on the left, then open it to see its best investment options and full reasoning."
      />

      <div className="analysis-layout">
        <aside className="analysis-left">
          <Search active={ticker} />
        </aside>

        <section className="analysis-right">
          {!ticker && !loading && (
            <div className="empty-panel subtle">
              <h3>Pick a market to analyze</h3>
              <p>Search on the left and open a market. Its odds, fair value, metrics, and recommendation appear here.</p>
            </div>
          )}
          {loading && <Loading text={`Analyzing ${ticker}…`} />}
          {error && !loading && <ErrorState text={error} />}
          {rec && !loading && (
            <>
              <Analysis rec={rec} />
              <button className="btn ghost detail-rerun" onClick={() => load(true)} disabled={loading}>
                Re-run analysis
              </button>
            </>
          )}
        </section>
      </div>
    </div>
  );
}

function Section({ title, items, tone }: { title: string; items: string[]; tone?: "warn" }) {
  if (!items || items.length === 0) return null;
  return (
    <div className={`acard ${tone ?? ""}`}>
      <h4>{title}</h4>
      <ul>
        {items.map((it, i) => (
          <li key={i}>{it}</li>
        ))}
      </ul>
    </div>
  );
}
