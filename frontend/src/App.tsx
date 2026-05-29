import { useEffect, useState } from "react";
import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import MarketDetail from "./pages/MarketDetail";
import TrackRecord from "./pages/TrackRecord";
import { IconAnalysis, IconBolt, IconPicks, IconTrack } from "./components/icons";
import { api, Status } from "./api/client";

function timeAgo(ts: number | null): string {
  if (!ts) return "—";
  const s = Math.max(0, Math.floor(Date.now() / 1000 - ts));
  if (s < 60) return `${s}s ago`;
  if (s < 3600) return `${Math.floor(s / 60)}m ago`;
  return `${Math.floor(s / 3600)}h ago`;
}

function EngineStatus() {
  const [s, setS] = useState<Status | null>(null);
  useEffect(() => {
    let alive = true;
    const load = () => api.status().then((d) => alive && setS(d)).catch(() => {});
    load();
    const id = setInterval(load, 15000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const aiOn = s?.ai_enabled;
  return (
    <div className="engine">
      <div className="engine-row">
        <span className={`dot ${aiOn ? "live" : "idle"}`} />
        <span className="engine-label">
          AI engine <strong>{aiOn ? "online" : "off"}</strong>
        </span>
      </div>
      {s && (
        <dl className="engine-meta">
          <div>
            <dt>Scanned</dt>
            <dd>{s.last_market_count?.toLocaleString() ?? "—"}</dd>
          </div>
          <div>
            <dt>Analyzed</dt>
            <dd>{s.last_analyzed_count ?? "—"}</dd>
          </div>
          <div>
            <dt>Refreshed</dt>
            <dd>{timeAgo(s.last_refresh_at)}</dd>
          </div>
        </dl>
      )}
    </div>
  );
}

const NAV = [
  { to: "/", end: true, label: "Best Picks", icon: IconPicks },
  { to: "/market", end: false, label: "Market Analysis", icon: IconAnalysis },
  { to: "/track", end: false, label: "Track Record", icon: IconTrack },
];

export default function App() {
  return (
    <div className="layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">
            <IconBolt size={18} />
          </div>
          <div className="brand-text">
            <span className="brand-name">Quant Desk</span>
            <span className="brand-sub">FOR KALSHI</span>
          </div>
        </div>

        <nav className="nav">
          {NAV.map(({ to, end, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={end} className="nav-item">
              <span className="nav-icon">
                <Icon />
              </span>
              <span className="nav-label">{label}</span>
              <span className="nav-rail" />
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-foot">
          <EngineStatus />
          <p className="legal">
            Informational only. <strong>Not financial advice.</strong> No trading, no login.
          </p>
        </div>
      </aside>

      <main className="main">
        <div className="main-inner">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/market" element={<MarketDetail />} />
            <Route path="/market/:ticker" element={<MarketDetail />} />
            <Route path="/track" element={<TrackRecord />} />
          </Routes>
        </div>
      </main>
    </div>
  );
}
