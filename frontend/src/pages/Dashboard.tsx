import { useEffect, useState } from "react";
import { api, RecommendationsResponse } from "../api/client";
import { ErrorState, Loading, PageHeader, PickCard, Stat, StatStrip } from "../components/common";

export default function Dashboard() {
  const [data, setData] = useState<RecommendationsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load(refresh = false) {
    setLoading(true);
    setError(null);
    try {
      setData(await api.recommendations(refresh));
    } catch (e) {
      setError(String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load(false);
  }, []);

  const recs = data?.recommendations ?? [];

  return (
    <div>
      <PageHeader
        title="Best Picks"
        subtitle="Ranked investment recommendations across every open Kalshi market, sorted by risk-adjusted edge."
        actions={
          <button className="btn" onClick={() => load(true)} disabled={loading}>
            {loading ? "Analyzing…" : "Refresh analysis"}
          </button>
        }
      />

      {data && (
        <StatStrip>
          <Stat label="Markets scanned" value={data.market_count.toLocaleString()} />
          <Stat label="Deep-analyzed" value={String(data.analyzed_count)} />
          <Stat label="Actionable picks" value={String(recs.length)} tone={recs.length ? "accent" : undefined} />
          <Stat
            label="AI engine"
            value={data.ai_enabled ? "Online" : "Off"}
            tone={data.ai_enabled ? "pos" : undefined}
          />
        </StatStrip>
      )}

      {loading && <Loading text="Running the analytical pipeline…" />}
      {error && <ErrorState text={`Failed to load: ${error}`} />}

      {data && !loading && recs.length > 0 && (
        <div className="pick-grid">
          {recs.map((r, i) => (
            <PickCard key={r.ticker} rec={r} index={i} />
          ))}
        </div>
      )}

      {data && !loading && recs.length === 0 && (
        <div className="empty-panel">
          {data.ai_enabled ? (
            <>
              <h3>No positive-edge picks right now</h3>
              <p>
                The engine analyzed {data.analyzed_count} candidate markets and didn't find any with a
                favorable risk/reward gap versus their current price. This is normal: efficient markets
                rarely leave easy edges. Try refreshing later as prices and news move.
              </p>
              <button className="btn" onClick={() => load(true)}>
                Refresh analysis
              </button>
            </>
          ) : (
            <>
              <span className="badge-off">AI engine off</span>
              <h3>No recommendations without the analysis engine</h3>
              <p>
                Picks require an independent <strong>fair-probability</strong> estimate to compare against
                each market's price. That estimate comes from the Claude analysis layer, which is currently
                disabled. Until it's on, every market is marked <em>PASS</em>.
              </p>
              <p className="hint">
                To enable it, add <code>ANTHROPIC_API_KEY</code> to <code>backend/.env</code> and refresh.
                You can still explore live odds and metrics under <strong>Market Analysis</strong>.
              </p>
            </>
          )}
        </div>
      )}
    </div>
  );
}
