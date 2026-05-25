"use client";
/*
  QuantVista AI - Next.js starter dashboard
  Mirrors the Streamlit layout. To wire to real data, expose backend.engine.analyze()
  through a FastAPI endpoint and replace the SAMPLE constant with a fetch call:
      const res = await fetch(`${process.env.QV_API_BASE}/analyze?q=${ticker}`);
*/

import { useMemo, useState } from "react";

type Sub = "value" | "growth" | "quality" | "risk" | "momentum";
type Bundle = {
  query: string;
  sector: string;
  overview: {
    long_name?: string; ticker: string;
    current_price?: number; market_cap?: number;
    fifty_two_week_high?: number; fifty_two_week_low?: number;
    summary?: string;
  };
  analysis: Record<string, number | null>;
  relative_multiples: Record<string, { value: number | null; typical: number; signal: string | null }>;
  dcf: null | {
    intrinsic_per_share: number | null; current_price: number | null; upside: number | null;
    assumptions: { fcf_growth_high: number; fcf_growth_terminal: number; discount_rate: number; high_years: number; base_fcf: number };
  };
  scoring: {
    sub_scores: Record<Sub, number | null>;
    composite: number; verdict: string; confidence: number; confidence_reasons: string[];
  };
  recommendation: { label: string; tone: string; pros: [string, number][]; cons: [string, number][] };
  narrative: { headline: string; summary: string; disclaimer: string };
};

const SAMPLE: Bundle = {
  query: "TCS", sector: "IT",
  overview: {
    long_name: "Tata Consultancy Services Limited", ticker: "TCS.NS",
    current_price: 3850.0, market_cap: 14e12,
    fifty_two_week_high: 4250, fifty_two_week_low: 3050,
    summary: "TCS is India's largest IT services firm by revenue, delivering technology consulting and digital transformation services globally.",
  },
  analysis: {
    revenue_yoy: 0.06, earnings_yoy: 0.09, operating_margin: 0.24, net_margin: 0.19,
    roe: 0.40, roce: 0.55, debt_to_equity: 0.10, net_debt_to_ebitda: -0.8, fcf_margin: 0.18,
  },
  relative_multiples: {
    pe:         { value: 29.4, typical: 28,  signal: "fair" },
    forward_pe: { value: 26.1, typical: 28,  signal: "fair" },
    ev_ebitda:  { value: 19.8, typical: 18,  signal: "fair" },
    pb:         { value: 12.5, typical: 3.5, signal: "rich" },
    ps:         { value: 6.0,  typical: 5,   signal: "fair" },
  },
  dcf: {
    intrinsic_per_share: 4120, current_price: 3850, upside: 0.07,
    assumptions: { fcf_growth_high: 0.09, fcf_growth_terminal: 0.045, discount_rate: 0.10, high_years: 5, base_fcf: 4.5e11 },
  },
  scoring: {
    sub_scores: { value: 52, growth: 48, quality: 88, risk: 78, momentum: 55 },
    composite: 64.2, verdict: "Modestly Undervalued", confidence: 0.78,
    confidence_reasons: ["Core financials are well populated.", "Factor sub-scores broadly agree."],
  },
  recommendation: { label: "Buy", tone: "constructive", pros: [["quality", 88], ["risk", 78]], cons: [["growth", 48]] },
  narrative: {
    headline: "QuantVista AI assigns a 78% model-confidence that TCS appears 'Modestly Undervalued' under current assumptions, with a working recommendation of 'Buy'.",
    summary: "TCS sits in the IT bucket. Growth is muted at ~6% YoY but quality is exceptional with 40% ROE and clean cash conversion. Valuation looks fair on P/E and EV/EBITDA, rich on P/B (typical for asset-light IT services).",
    disclaimer: "These are model-derived signals based on historical financials and simplified assumptions; they are NOT investment advice.",
  },
};

const fmtPct = (x: number | null | undefined, d = 2) => (x == null ? "—" : `${(x * 100).toFixed(d)}%`);
const fmtNum = (x: number | null | undefined, d = 2) => (x == null ? "—" : x.toFixed(d));
const fmtCr  = (x: number | null | undefined) => {
  if (x == null) return "—";
  if (Math.abs(x) >= 1e12) return `₹${(x/1e12).toFixed(2)}T`;
  if (Math.abs(x) >= 1e7)  return `₹${(x/1e7).toFixed(2)}Cr`;
  return `₹${x.toLocaleString("en-IN")}`;
};

function Tag({ children, kind }: { children: React.ReactNode; kind?: string }) {
  return <span className={`qv-tag ${kind || ""}`}>{children}</span>;
}

function MetricCard({ label, value, sub }: { label: string; value: string; sub?: string }) {
  return (
    <div className="qv-card">
      <div className="text-[10px] uppercase tracking-widest text-muted">{label}</div>
      <div className="text-2xl font-semibold mt-1">{value}</div>
      {sub && <div className="text-[11px] text-dim mt-1">{sub}</div>}
    </div>
  );
}

function FactorBar({ label, value }: { label: string; value: number | null }) {
  const v = value ?? 0;
  return (
    <div className="space-y-1">
      <div className="flex justify-between text-xs text-muted">
        <span className="capitalize">{label}</span><span className="text-text">{Math.round(v)}</span>
      </div>
      <div className="h-2 rounded bg-[#1A2335] overflow-hidden">
        <div className="h-full bg-gradient-to-r from-accent to-[#38D996]" style={{ width: `${v}%` }} />
      </div>
    </div>
  );
}

export default function Page() {
  const [ticker, setTicker] = useState("TCS");
  const b = SAMPLE;
  const recClass = useMemo(() => {
    const map: Record<string, string> = {
      "Strong Buy": "text-accent", "Buy": "text-[#38D996]", "Hold": "text-warn", "Avoid": "text-danger",
    };
    return map[b.recommendation.label] || "text-text";
  }, [b.recommendation.label]);

  return (
    <main className="max-w-7xl mx-auto px-6 py-8 space-y-6">
      <header className="flex items-baseline gap-4">
        <h1 className="text-2xl font-bold tracking-wide">QuantVista AI</h1>
        <span className="text-[10px] uppercase tracking-[2px] text-dim">
          Indian Equity Research · Decision Support
        </span>
      </header>

      <div className="flex gap-2">
        <input
          className="flex-1 rounded-md bg-panel2 border border-border px-3 py-2 placeholder:text-dim outline-none focus:border-accent"
          placeholder="Search ticker or company (e.g. TCS, Zomato, RELIANCE)"
          value={ticker} onChange={(e) => setTicker(e.target.value)}
        />
        <button className="rounded-md bg-accent text-bg font-semibold px-4">Analyze</button>
      </div>

      <section className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="qv-card lg:col-span-3">
          <div className="flex items-center gap-3">
            <h2 className="text-xl font-semibold">{b.overview.long_name}</h2>
            <Tag>{b.overview.ticker}</Tag>
            <Tag>{b.sector}</Tag>
          </div>
          <p className="text-sm text-muted mt-2 leading-relaxed">{b.overview.summary}</p>
        </div>
        <MetricCard label="Last price" value={fmtCr(b.overview.current_price)} />
        <MetricCard label="Market cap" value={fmtCr(b.overview.market_cap)} />
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="qv-card lg:col-span-3">
          <div className="text-[10px] uppercase tracking-widest text-muted">QuantVista Recommendation</div>
          <div className={`text-4xl font-bold mt-2 ${recClass}`}>{b.recommendation.label}</div>
          <div className="text-sm text-muted mt-1">
            {b.scoring.verdict} · composite <span className="text-text font-semibold">{b.scoring.composite.toFixed(1)}/100</span>
          </div>
          <p className="text-sm text-[#C9D3E0] mt-4 leading-relaxed">{b.narrative.headline}</p>
        </div>
        <div className="qv-card lg:col-span-2">
          <div className="text-[10px] uppercase tracking-widest text-muted">Model confidence</div>
          <div className="text-3xl font-semibold mt-1">{Math.round(b.scoring.confidence * 100)}%</div>
          <div className="h-2 mt-2 bg-[#1A2335] rounded overflow-hidden">
            <div className="h-full bg-gradient-to-r from-accent to-[#38D996]" style={{ width: `${b.scoring.confidence * 100}%` }} />
          </div>
          <ul className="text-xs text-dim mt-3 list-disc list-inside space-y-1">
            {b.scoring.confidence_reasons.map((r, i) => <li key={i}>{r}</li>)}
          </ul>
        </div>
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="qv-card lg:col-span-2 space-y-3">
          <div className="text-[10px] uppercase tracking-widest text-muted">Factor sub-scores</div>
          {(Object.keys(b.scoring.sub_scores) as Sub[]).map(k => (
            <FactorBar key={k} label={k} value={b.scoring.sub_scores[k]} />
          ))}
        </div>
        <div className="qv-card lg:col-span-3">
          <div className="text-[10px] uppercase tracking-widest text-muted mb-2">Relative valuation</div>
          <table className="w-full text-sm">
            <thead>
              <tr className="text-dim text-[10px] uppercase tracking-widest">
                <th className="text-left py-2">Multiple</th>
                <th className="text-left">Value</th>
                <th className="text-left">Sector typical</th>
                <th className="text-left">Signal</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(b.relative_multiples).map(([k, v]) => (
                <tr key={k} className="border-t border-border">
                  <td className="py-2 capitalize text-muted">{k.replace("_", " ")}</td>
                  <td>{fmtNum(v.value)}</td>
                  <td className="text-dim">~ {fmtNum(v.typical)}</td>
                  <td><Tag kind={v.signal || "fair"}>{(v.signal || "fair").toUpperCase()}</Tag></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="qv-card">
        <div className="text-[10px] uppercase tracking-widest text-muted">AI explanation</div>
        <p className="text-sm text-[#C9D3E0] mt-2 leading-relaxed">{b.narrative.summary}</p>
        <p className="text-xs text-dim mt-3 italic">{b.narrative.disclaimer}</p>
      </section>

      <footer className="text-xs text-dim pt-6 border-t border-border">
        QuantVista AI is a research and decision-support prototype. Not investment advice.
      </footer>
    </main>
  );
}
