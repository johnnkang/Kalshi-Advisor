import { useEffect, useState } from "react";
import { api, TrackRecord as TR } from "../api/client";
import { ErrorState, Loading, PageHeader, Stat, StatStrip } from "../components/common";

export default function TrackRecord() {
  const [data, setData] = useState<TR | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      try {
        setData(await api.trackRecord());
      } catch (e) {
        setError(String(e));
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  return (
    <div>
      <PageHeader
        title="Track Record"
        subtitle="How past recommendations actually resolved: hit rate, ROI, and probability calibration."
      />

      {loading && <Loading text="Checking settled markets…" />}
      {error && <ErrorState text={error} />}

      {data && !loading && (
        <>
          <StatStrip>
            <Stat label="Graded picks" value={String(data.graded_count)} />
            <Stat label="Hit rate" value={pct(data.hit_rate)} tone={data.hit_rate != null && data.hit_rate >= 0.5 ? "pos" : undefined} />
            <Stat label="Avg ROI" value={data.avg_roi == null ? "—" : `${(data.avg_roi * 100).toFixed(1)}%`} tone={roiTone(data.avg_roi)} />
            <Stat label="P&L / contract" value={data.total_pnl_per_contract == null ? "—" : `$${data.total_pnl_per_contract.toFixed(2)}`} tone={roiTone(data.total_pnl_per_contract)} />
            <Stat label="Brier (↓ better)" value={data.brier_score == null ? "—" : data.brier_score.toFixed(3)} />
          </StatStrip>

          {data.graded_count === 0 ? (
            <div className="empty-panel subtle">
              <h3>No settled picks yet</h3>
              <p>
                Once recommended markets resolve, each pick is scored here against its real outcome,
                with running hit rate, ROI, and a Brier calibration score.
              </p>
            </div>
          ) : (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Market</th>
                    <th>Side</th>
                    <th className="num">Entry</th>
                    <th className="num">Fair</th>
                    <th>Outcome</th>
                    <th>Result</th>
                    <th className="num">ROI</th>
                  </tr>
                </thead>
                <tbody>
                  {data.picks.map((p) => (
                    <tr key={p.ticker}>
                      <td className="td-title">{p.title}</td>
                      <td className="mono">{p.side}</td>
                      <td className="num mono">${p.entry_price.toFixed(2)}</td>
                      <td className="num mono">{p.fair_prob == null ? "—" : `${Math.round(p.fair_prob * 100)}%`}</td>
                      <td className="mono">{p.outcome.toUpperCase()}</td>
                      <td>
                        <span className={`pill ${p.won ? "pos" : "neg"}`}>{p.won ? "WON" : "LOST"}</span>
                      </td>
                      <td className={`num mono ${p.roi >= 0 ? "pos" : "neg"}`}>
                        {p.roi >= 0 ? "+" : ""}
                        {(p.roi * 100).toFixed(0)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}
    </div>
  );
}

function pct(v: number | null) {
  return v == null ? "—" : `${(v * 100).toFixed(0)}%`;
}
function roiTone(v: number | null): "pos" | "neg" | undefined {
  if (v == null) return undefined;
  return v >= 0 ? "pos" : "neg";
}
