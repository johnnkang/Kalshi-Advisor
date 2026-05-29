import { ReactNode } from "react";
import { Link } from "react-router-dom";
import { Recommendation } from "../api/client";

export function PageHeader({
  title,
  subtitle,
  actions,
}: {
  title: string;
  subtitle?: string;
  actions?: ReactNode;
}) {
  return (
    <header className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="page-sub">{subtitle}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </header>
  );
}

export function StatStrip({ children }: { children: ReactNode }) {
  return <div className="stat-strip">{children}</div>;
}

export function Stat({
  label,
  value,
  tone,
}: {
  label: string;
  value: string;
  tone?: "pos" | "neg" | "accent";
}) {
  return (
    <div className="stat">
      <div className="stat-label">{label}</div>
      <div className={`stat-value mono ${tone ?? ""}`}>{value}</div>
    </div>
  );
}

export function ProbabilityBar({ value, label }: { value: number | null; label?: string }) {
  const pct = value == null ? 0 : Math.round(value * 100);
  return (
    <div className="prob">
      {label && <span className="prob-name">{label}</span>}
      <div className="prob-track">
        <div className="prob-fill" style={{ width: `${pct}%` }} />
      </div>
      <span className="prob-val mono">{value == null ? "—" : `${pct}%`}</span>
    </div>
  );
}

export function SideBadge({ side, large }: { side: string; large?: boolean }) {
  const cls = side === "YES" ? "yes" : side === "NO" ? "no" : "pass";
  const text = side === "PASS" ? "PASS" : `BUY ${side}`;
  return <span className={`sidebadge ${cls} ${large ? "lg" : ""}`}>{text}</span>;
}

function pct(v: number | null | undefined) {
  return v == null ? "—" : `${(v * 100).toFixed(1)}%`;
}

export function PickCard({ rec, index = 0 }: { rec: Recommendation; index?: number }) {
  const edgePts = rec.edge == null ? null : rec.edge * 100;
  return (
    <Link
      to={`/market/${encodeURIComponent(rec.ticker)}`}
      className="pick"
      style={{ animationDelay: `${Math.min(index, 12) * 40}ms` }}
    >
      <div className="pick-top">
        <span className="ticker mono">{rec.ticker}</span>
        {rec.category && <span className="chip">{rec.category}</span>}
      </div>

      <div className="pick-head">
        <SideBadge side={rec.side} />
        {edgePts != null && (
          <div className={`edge-hero mono ${edgePts > 0 ? "pos" : edgePts < 0 ? "neg" : ""}`}>
            {edgePts > 0 ? "+" : ""}
            {edgePts.toFixed(1)}
            <span className="edge-unit">pts edge</span>
          </div>
        )}
      </div>

      <h3 className="pick-title">{rec.subtitle && rec.subtitle !== rec.title ? rec.subtitle : rec.title}</h3>
      {rec.subtitle && rec.subtitle !== rec.title && <div className="pick-ctx">{rec.title}</div>}

      <div className="pick-bars">
        <ProbabilityBar value={rec.implied_prob} label="Market" />
        <ProbabilityBar value={rec.fair_prob} label="Fair" />
      </div>

      <div className="pick-metrics">
        <MiniStat label="EV / contract" value={rec.expected_value == null ? "—" : `$${rec.expected_value.toFixed(2)}`} />
        <MiniStat label="Reward / risk" value={rec.reward_risk == null ? "—" : `${rec.reward_risk}×`} />
        <MiniStat label="Size" value={rec.suggested_fraction == null ? "—" : pct(rec.suggested_fraction)} />
        <MiniStat label="Conf." value={rec.confidence == null ? "—" : pct(rec.confidence)} />
      </div>

      {rec.summary && <p className="pick-summary">{rec.summary}</p>}
    </Link>
  );
}

function MiniStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="ministat">
      <span className="ministat-label">{label}</span>
      <span className="ministat-value mono">{value}</span>
    </div>
  );
}

export function Loading({ text }: { text: string }) {
  return (
    <div className="state loading">
      <span className="spinner" />
      {text}
    </div>
  );
}

export function ErrorState({ text }: { text: string }) {
  return <div className="state error">{text}</div>;
}
