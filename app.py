"""
QuantVista AI - Streamlit Dashboard
===================================
Run with:  streamlit run app.py
"""

from __future__ import annotations
import math
from typing import Optional

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from backend import engine
from backend.universe import UNIVERSE, sectors


st.set_page_config(
    page_title="QuantVista AI — Indian Equity Research",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
.stApp { background-color: #0B0F17; color: #E6EDF3; }
section[data-testid="stSidebar"] { background: #0E1422; border-right: 1px solid #1F2A3C; }
.qv-card {
  background: linear-gradient(180deg, #121826 0%, #0F1422 100%);
  border: 1px solid #1F2A3C; border-radius: 10px; padding: 14px 16px;
  box-shadow: 0 0 0 1px rgba(0,229,160,0.04) inset;
}
.qv-card h4 { color: #9AA7B8; font-size: 11px; letter-spacing: 1px;
  text-transform: uppercase; margin: 0 0 6px 0; font-weight: 500; }
.qv-card .v { color: #E6EDF3; font-size: 22px; font-weight: 600; line-height: 1.1; }
.qv-card .d { color: #6E7B8E; font-size: 11px; margin-top: 4px; }
.qv-pos { color: #00E5A0; } .qv-neg { color: #FF6B6B; }
.qv-tag { display: inline-block; padding: 3px 9px; border-radius: 999px;
  font-size: 11px; font-weight: 600; letter-spacing: 0.3px; border: 1px solid #1F2A3C; }
.qv-tag.cheap { background: rgba(0,229,160,0.10); color: #00E5A0; border-color: rgba(0,229,160,0.35); }
.qv-tag.rich  { background: rgba(255,107,107,0.10); color: #FF6B6B; border-color: rgba(255,107,107,0.35); }
.qv-tag.fair  { background: rgba(255,193,7,0.08); color: #FFC107; border-color: rgba(255,193,7,0.30); }
.qv-rec { border-radius: 14px; padding: 18px 22px; border: 1px solid #1F2A3C;
  background: linear-gradient(135deg, #101A2C 0%, #0E1422 100%); }
.qv-rec .label { font-size: 32px; font-weight: 700; letter-spacing: 0.5px; }
.qv-rec.strong_buy .label { color: #00E5A0; }
.qv-rec.buy .label { color: #38D996; }
.qv-rec.hold .label { color: #FFC107; }
.qv-rec.avoid .label { color: #FF6B6B; }
.qv-rec .meta { color: #9AA7B8; font-size: 12px; }
.qv-headline { color: #C9D3E0; font-size: 14px; line-height: 1.55; }
.qv-confidence-bar { height: 8px; background: #1A2335; border-radius: 4px; overflow: hidden; }
.qv-confidence-fill { height: 100%; background: linear-gradient(90deg, #00E5A0 0%, #38D996 100%); }
hr { border-color: #1F2A3C; }
.small-caps { font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; color: #6E7B8E; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def fmt_money(x: Optional[float], currency: str = "₹") -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)): return "—"
    a = abs(x)
    if a >= 1e12: return f"{currency}{x/1e12:.2f}T"
    if a >= 1e9:  return f"{currency}{x/1e9:.2f}B"
    if a >= 1e7:  return f"{currency}{x/1e7:.2f}Cr"
    if a >= 1e5:  return f"{currency}{x/1e5:.2f}L"
    return f"{currency}{x:,.0f}"

def fmt_pct(x, digits=2): return "—" if x is None else f"{x*100:.{digits}f}%"
def fmt_num(x, digits=2): return "—" if x is None else f"{x:.{digits}f}"

def metric_card(col, label, value, delta=None, delta_pos=None):
    d_class = "qv-pos" if delta_pos else ("qv-neg" if delta_pos is False else "")
    delta_html = f'<div class="d {d_class}">{delta}</div>' if delta else ""
    col.markdown(
        f'<div class="qv-card"><h4>{label}</h4><div class="v">{value}</div>{delta_html}</div>',
        unsafe_allow_html=True,
    )


# Sidebar
with st.sidebar:
    st.markdown("### 📈 QuantVista AI")
    st.caption("AI-assisted Indian equity research")
    st.markdown("---")

    options = [f"{s.name} ({s.ticker})" for s in UNIVERSE]
    default_idx = next((i for i, s in enumerate(UNIVERSE) if s.ticker == "TCS.NS"), 0)
    pick = st.selectbox("Search the universe", options, index=default_idx)
    typed = st.text_input("…or type a name / ticker", value="", placeholder="e.g. Zomato, ITC, RELIANCE")
    query = typed.strip() if typed.strip() else pick.split("(")[-1].rstrip(")")
    with_peers = st.toggle("Include peer comparison", value=True)
    peer_limit = st.slider("Peers to fetch", 2, 8, 5)
    st.markdown("---")
    st.caption(f"Universe size: **{len(UNIVERSE)} stocks** across **{len(sectors())} sectors**")
    st.caption("Data: Yahoo Finance via yfinance")


st.markdown(
    """
    <div style="display:flex;align-items:baseline;gap:14px;margin-bottom:6px;">
      <span style="font-size:24px;font-weight:700;letter-spacing:0.4px;">QuantVista AI</span>
      <span class="small-caps">Indian Equity Research · Decision Support</span>
    </div>
    <p style="color:#9AA7B8;margin-top:0;">
      A multi-factor screener and valuation lab. Outputs are <b>model-confidence</b>
      signals — not guarantees.
    </p>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False, ttl=900)
def run_analysis(q: str, peers_on: bool, n: int):
    return engine.analyze(q, with_peers=peers_on, peer_limit=n)


with st.spinner(f"Pulling fundamentals and computing factors for **{query}**…"):
    bundle = run_analysis(query, with_peers, peer_limit)

if not bundle:
    st.error(f"Could not resolve **{query}** to a known Indian listing in the universe.")
    st.stop()

ov = bundle["overview"]; an = bundle["analysis"]; rel = bundle["relative_multiples"]
dcf = bundle["dcf"]; score = bundle["scoring"]; rec = bundle["recommendation"]
narr = bundle["narrative"]; sector = bundle["sector"]; profile = bundle["sector_profile"]


# Company header
c1, c2 = st.columns([3, 2])
with c1:
    st.markdown(
        f"### {ov.get('long_name') or bundle['stock'].name}  "
        f"<span class='qv-tag'>{bundle['stock'].ticker}</span>  "
        f"<span class='qv-tag'>{sector}</span>",
        unsafe_allow_html=True,
    )
    if ov.get("summary"):
        st.markdown(
            f"<div style='color:#9AA7B8;font-size:13px;line-height:1.55;'>"
            f"{ov['summary'][:480]}{'…' if len(ov['summary']) > 480 else ''}</div>",
            unsafe_allow_html=True,
        )
    st.caption(f"Sector profile · {profile.description}")

with c2:
    price = ov.get("current_price"); prev = ov.get("previous_close")
    change = (price - prev) if (price is not None and prev is not None) else None
    chg_pct = (change / prev) if (change is not None and prev) else None
    delta = pos = None
    if change is not None and chg_pct is not None:
        delta = f"{change:+.2f} ({chg_pct*100:+.2f}%)"; pos = change >= 0
    a, b, c = st.columns(3)
    metric_card(a, "Last price", fmt_money(price), delta, pos)
    metric_card(b, "Market cap", fmt_money(ov.get("market_cap")))
    metric_card(c, "52w range", f"{fmt_money(ov.get('fifty_two_week_low'))} – {fmt_money(ov.get('fifty_two_week_high'))}")

st.markdown("<br>", unsafe_allow_html=True)


# Recommendation + Confidence
left, right = st.columns([3, 2])
with left:
    label = rec["label"]; klass = label.lower().replace(" ", "_")
    st.markdown(
        f"""
        <div class="qv-rec {klass}">
          <div class="meta">QUANTVISTA RECOMMENDATION · {rec.get('tone','').upper()}</div>
          <div class="label">{label}</div>
          <div class="meta" style="margin-top:6px;">{score['verdict']} · composite score
            <b style="color:#E6EDF3;">{score['composite']}/100</b></div>
          <div style="margin-top:14px;" class="qv-headline">{narr['headline']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right:
    conf_pct = int(score["confidence"] * 100)
    st.markdown(
        f"""
        <div class="qv-card">
          <h4>Model confidence</h4>
          <div class="v">{conf_pct}%</div>
          <div class="qv-confidence-bar" style="margin-top:8px;">
            <div class="qv-confidence-fill" style="width:{conf_pct}%;"></div>
          </div>
          <div class="d" style="margin-top:10px;">
            Confidence reflects (a) factor agreement, (b) data completeness, (c) sub-score coverage.<br>
            Bounded to a realistic [35%, 92%] range to avoid false certainty.
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if score.get("confidence_reasons"):
        with st.expander("Why this confidence?"):
            for r in score["confidence_reasons"]:
                st.markdown(f"- {r}")

st.markdown("<br>", unsafe_allow_html=True)


# Factor radar + key metrics
st.markdown("#### Factor breakdown")
fc1, fc2 = st.columns([2, 3])

with fc1:
    factors = score["sub_scores"]
    labels = ["Value", "Growth", "Quality", "Risk", "Momentum"]
    keys = ["value", "growth", "quality", "risk", "momentum"]
    vals = [factors.get(k) or 0 for k in keys]
    radar = go.Figure()
    radar.add_trace(go.Scatterpolar(
        r=vals + [vals[0]], theta=labels + [labels[0]], fill="toself",
        line=dict(color="#00E5A0", width=2), fillcolor="rgba(0,229,160,0.18)",
        name="Sub-scores",
    ))
    radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="#1F2A3C", tickfont=dict(color="#6E7B8E")),
            angularaxis=dict(gridcolor="#1F2A3C", tickfont=dict(color="#C9D3E0")),
            bgcolor="#0B0F17",
        ),
        paper_bgcolor="#0B0F17",
        margin=dict(l=20, r=20, t=20, b=20), height=320, showlegend=False,
    )
    st.plotly_chart(radar, width="stretch")

with fc2:
    g1, g2, g3, g4 = st.columns(4)
    metric_card(g1, "Revenue YoY", fmt_pct(an.get("revenue_yoy")))
    metric_card(g2, "Earnings YoY", fmt_pct(an.get("earnings_yoy")))
    metric_card(g3, "Op margin", fmt_pct(an.get("operating_margin")))
    metric_card(g4, "Net margin", fmt_pct(an.get("net_margin")))
    h1, h2, h3, h4 = st.columns(4)
    metric_card(h1, "ROE", fmt_pct(an.get("roe")))
    metric_card(h2, "ROCE", fmt_pct(an.get("roce")))
    metric_card(h3, "Debt / Equity", fmt_num(an.get("debt_to_equity")))
    metric_card(h4, "Net debt / EBITDA", fmt_num(an.get("net_debt_to_ebitda")))


st.markdown("<br>", unsafe_allow_html=True)


# Valuation panel
st.markdown("#### Valuation")
vc1, vc2 = st.columns([3, 2])
with vc1:
    def vrow(name, node):
        sig = node.get("signal") or "fair"
        tag = f'<span class="qv-tag {sig}">{sig.upper()}</span>'
        return (
            f'<tr><td style="color:#9AA7B8;padding:6px 8px;">{name}</td>'
            f'<td style="padding:6px 8px;">{fmt_num(node.get("value"))}</td>'
            f'<td style="color:#6E7B8E;padding:6px 8px;">~ {fmt_num(node.get("typical"))}</td>'
            f'<td style="padding:6px 8px;">{tag}</td></tr>'
        )
    rows = [vrow("Trailing P/E", rel["pe"]), vrow("Forward P/E", rel["forward_pe"]),
            vrow("EV / EBITDA", rel["ev_ebitda"]), vrow("Price / Book", rel["pb"]),
            vrow("Price / Sales", rel["ps"])]
    st.markdown(
        f"""
        <div class="qv-card" style="padding:8px 6px;">
          <table style="width:100%;border-collapse:collapse;font-size:13px;">
            <thead><tr style="color:#6E7B8E;font-size:11px;letter-spacing:1px;">
              <th style="text-align:left;padding:6px 8px;">MULTIPLE</th>
              <th style="text-align:left;padding:6px 8px;">VALUE</th>
              <th style="text-align:left;padding:6px 8px;">SECTOR TYPICAL</th>
              <th style="text-align:left;padding:6px 8px;">SIGNAL</th>
            </tr></thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
        </div>
        """,
        unsafe_allow_html=True,
    )

with vc2:
    if dcf:
        a = dcf["assumptions"]
        st.markdown(
            f"""
            <div class="qv-card">
              <h4>Simplified DCF</h4>
              <div class="v">{fmt_money(dcf.get('intrinsic_per_share'))}<span style="color:#6E7B8E;font-size:13px;font-weight:400;"> / share</span></div>
              <div class="d">Current: {fmt_money(dcf.get('current_price'))} · Upside:
                <b class="{ 'qv-pos' if (dcf.get('upside') or 0) > 0 else 'qv-neg' }">
                  {fmt_pct(dcf.get('upside'))}</b></div>
              <hr style="border-color:#1F2A3C;">
              <div class="d">
                Stage-1 growth: <b>{fmt_pct(a['fcf_growth_high'])}</b> for {a['high_years']} yrs ·
                terminal: <b>{fmt_pct(a['fcf_growth_terminal'])}</b><br>
                Discount rate (WACC proxy): <b>{fmt_pct(a['discount_rate'])}</b><br>
                Base FCF: <b>{fmt_money(a['base_fcf'])}</b>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info("DCF skipped — base FCF not available or non-positive. Using relative valuation only.")

st.markdown("<br>", unsafe_allow_html=True)


# Narrative
st.markdown("#### AI explanation")
st.markdown(f"<div class='qv-card qv-headline'>{narr['summary']}</div>", unsafe_allow_html=True)
with st.expander("Disclaimer"):
    st.write(narr["disclaimer"])

st.markdown("<br>", unsafe_allow_html=True)


# Charts
st.markdown("#### Charts")
hist = bundle["history"]
ch1, ch2 = st.columns([3, 2])

with ch1:
    if hist is not None and not hist.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist.index, y=hist["Close"], mode="lines",
                                 line=dict(color="#00E5A0", width=1.5), name="Close"))
        if "Close" in hist.columns and len(hist) > 50:
            ma50 = hist["Close"].rolling(50).mean()
            ma200 = hist["Close"].rolling(200).mean()
            fig.add_trace(go.Scatter(x=hist.index, y=ma50, name="MA 50",
                                     line=dict(color="#FFC107", width=1)))
            fig.add_trace(go.Scatter(x=hist.index, y=ma200, name="MA 200",
                                     line=dict(color="#FF6B6B", width=1)))
        fig.update_layout(
            paper_bgcolor="#0B0F17", plot_bgcolor="#0B0F17",
            font=dict(color="#9AA7B8"),
            xaxis=dict(gridcolor="#1F2A3C"),
            yaxis=dict(gridcolor="#1F2A3C", title="Price (₹)"),
            margin=dict(l=20, r=20, t=10, b=20), height=320,
            legend=dict(orientation="h", y=1.05),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("Price history unavailable.")

with ch2:
    rev_series = an.get("_revenue_series") or []
    ni_series = an.get("_net_income_series") or []
    if rev_series or ni_series:
        years = list(range(-len(rev_series) + 1, 1))
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        if rev_series:
            fig.add_trace(go.Bar(x=years, y=list(reversed(rev_series)),
                                 name="Revenue", marker=dict(color="rgba(0,229,160,0.55)")),
                          secondary_y=False)
        if ni_series:
            fig.add_trace(go.Scatter(x=years, y=list(reversed(ni_series)),
                                     name="Net income", line=dict(color="#FFC107", width=2)),
                          secondary_y=True)
        fig.update_layout(
            paper_bgcolor="#0B0F17", plot_bgcolor="#0B0F17", font=dict(color="#9AA7B8"),
            xaxis=dict(gridcolor="#1F2A3C", title="Years (latest = 0)"),
            yaxis=dict(gridcolor="#1F2A3C", title="Revenue (₹)"),
            margin=dict(l=20, r=20, t=10, b=20), height=320,
            legend=dict(orientation="h", y=1.05),
        )
        fig.update_yaxes(title_text="Net income (₹)", secondary_y=True, gridcolor="#1F2A3C")
        st.plotly_chart(fig, width="stretch")
    else:
        st.info("Annual statement series unavailable.")

st.markdown("<br>", unsafe_allow_html=True)


# Peer comparison
if with_peers and bundle["peers"]:
    st.markdown(f"#### Sector peers · {sector}")
    df = pd.DataFrame(bundle["peers"])
    show = df[["name", "ticker", "market_cap", "pe", "ev_ebitda", "pb", "ps", "roe", "op_margin", "rev_growth"]].copy()
    show.columns = ["Name", "Ticker", "Market cap", "P/E", "EV/EBITDA", "P/B", "P/S", "ROE", "Op margin", "Rev growth"]
    show["Market cap"] = show["Market cap"].apply(lambda x: fmt_money(x))
    for col in ["P/E", "EV/EBITDA", "P/B", "P/S"]:
        show[col] = show[col].apply(lambda x: fmt_num(x))
    for col in ["ROE", "Op margin", "Rev growth"]:
        show[col] = show[col].apply(lambda x: fmt_pct(x))

    # Style each row; styler must return exactly len(show.columns) values.
    subject_flags = df["is_subject"].tolist()
    n_cols = len(show.columns)

    def _row_style(row):
        try:
            is_subj = subject_flags[row.name]
        except (IndexError, TypeError):
            is_subj = False
        cell = "background-color: rgba(0,229,160,0.10); color: #E6EDF3;" if is_subj else ""
        return [cell] * n_cols

    styled = show.style.apply(_row_style, axis=1)
    st.dataframe(styled, width="stretch", hide_index=True)


st.markdown("---")
st.caption(
    "QuantVista AI is a research and decision-support prototype. "
    "Not investment advice. Numbers are derived from publicly available data and simplified models."
)
