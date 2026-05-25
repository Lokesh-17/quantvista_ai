"""
QuantVista AI - Natural-language Explainer (rule-based)
=======================================================
Deterministic templated narratives. Phrasing is probabilistic ("appears",
"model-confidence") so the platform reads like decision support, not a guarantee.
"""

from __future__ import annotations
from typing import Any, Dict, Optional


def _fmt_pct(x: Optional[float], digits: int = 1) -> str:
    return "n/a" if x is None else f"{x * 100:.{digits}f}%"


def _fmt_num(x: Optional[float], digits: int = 2) -> str:
    return "n/a" if x is None else f"{x:.{digits}f}"


def _phrase_growth(analysis: Dict[str, Any]) -> str:
    rev = analysis.get("revenue_yoy"); eps = analysis.get("earnings_yoy")
    rev_cagr = analysis.get("revenue_cagr_3y")
    bits = []
    if rev is not None:
        if   rev > 0.20: bits.append(f"revenue is expanding at a strong {_fmt_pct(rev)} YoY")
        elif rev > 0.08: bits.append(f"revenue growth of {_fmt_pct(rev)} YoY is healthy")
        elif rev > 0:    bits.append(f"revenue growth is muted at {_fmt_pct(rev)}")
        else:            bits.append(f"revenue contracted by {_fmt_pct(abs(rev))}")
    if eps is not None:
        if   eps > 0.25: bits.append(f"earnings are growing rapidly ({_fmt_pct(eps)})")
        elif eps > 0:    bits.append(f"earnings are growing modestly ({_fmt_pct(eps)})")
        else:            bits.append(f"earnings declined ({_fmt_pct(eps)})")
    if rev_cagr is not None and abs(rev_cagr) > 0.005:
        bits.append(f"with a 3-year revenue CAGR of {_fmt_pct(rev_cagr)}")
    return ", ".join(bits) if bits else "growth data is not available"


def _phrase_quality(analysis: Dict[str, Any]) -> str:
    parts = []
    roe = analysis.get("roe"); op = analysis.get("operating_margin"); cfo_ni = analysis.get("cfo_to_ni")
    if roe is not None:
        if   roe > 0.20: parts.append(f"high ROE of {_fmt_pct(roe)}")
        elif roe > 0.12: parts.append(f"respectable ROE of {_fmt_pct(roe)}")
        else:            parts.append(f"sub-par ROE of {_fmt_pct(roe)}")
    if op is not None:
        if   op > 0.20: parts.append(f"strong operating margins of {_fmt_pct(op)}")
        elif op > 0.10: parts.append(f"operating margins of {_fmt_pct(op)}")
        else:           parts.append(f"thin operating margins of {_fmt_pct(op)}")
    if cfo_ni is not None:
        if   cfo_ni >= 1.0: parts.append(f"clean cash conversion (CFO/NI = {_fmt_num(cfo_ni)})")
        elif cfo_ni < 0.6:  parts.append(f"weak cash conversion (CFO/NI = {_fmt_num(cfo_ni)})")
    return ", ".join(parts) if parts else "quality indicators are limited"


def _phrase_leverage(analysis: Dict[str, Any], sector: str) -> str:
    de = analysis.get("debt_to_equity"); nd_eb = analysis.get("net_debt_to_ebitda")
    structural = sector in {"Banking", "Financials", "Utilities"}
    if de is None and nd_eb is None: return ""
    if structural: return "Leverage is structural for this sector and is not flagged as a quality issue."
    if de is not None and de > 1.5: return f"Balance sheet looks stretched (Debt/Equity = {_fmt_num(de)})."
    if nd_eb is not None and nd_eb > 3: return f"Net debt to EBITDA of {_fmt_num(nd_eb)} is on the higher side."
    if (de is None or de < 0.5) and (nd_eb is None or nd_eb < 1):
        return "The balance sheet appears clean with low leverage."
    return "Leverage is moderate."


def _phrase_valuation(rel, dcf) -> str:
    pe = rel.get("pe", {}); eve = rel.get("ev_ebitda", {})
    bits = []
    if pe.get("value") is not None and pe.get("signal"):
        bits.append(f"P/E of {_fmt_num(pe['value'])} looks {pe['signal']} versus a sector-typical ~{_fmt_num(pe['typical'])}")
    if eve.get("value") is not None and eve.get("signal"):
        bits.append(f"EV/EBITDA of {_fmt_num(eve['value'])} looks {eve['signal']} versus ~{_fmt_num(eve['typical'])}")
    if dcf and dcf.get("upside") is not None:
        u = dcf["upside"]
        if   u >  0.10: bits.append(f"a simplified DCF implies ~{_fmt_pct(u, 0)} upside under the model's default assumptions")
        elif u < -0.10: bits.append(f"a simplified DCF implies ~{_fmt_pct(abs(u), 0)} downside under the model's default assumptions")
        else:           bits.append("the simplified DCF lands within ~10% of the current price")
    return "; ".join(bits) if bits else "valuation signals are inconclusive"


def explain(overview, analysis, rel, dcf, scoring, recommendation, sector: str):
    name = overview.get("long_name") or overview.get("name") or "The company"
    growth = _phrase_growth(analysis)
    quality = _phrase_quality(analysis)
    leverage = _phrase_leverage(analysis, sector)
    valuation = _phrase_valuation(rel, dcf)

    verdict = scoring["verdict"]; confidence = scoring["confidence"]; label = recommendation["label"]

    summary = (
        f"{name} ({overview.get('ticker')}) sits in the {sector} bucket. "
        f"On the growth lens, {growth}. "
        f"On quality, the company shows {quality}. "
        f"{leverage} "
        f"From a valuation standpoint, {valuation}. "
    ).strip().replace("  ", " ")

    headline = (
        f"QuantVista AI assigns a {int(confidence * 100)}% model-confidence to the view "
        f"that {name} appears '{verdict}' under current assumptions, "
        f"with a working recommendation of '{label}'."
    )

    pros_text = ""
    if recommendation.get("pros"):
        pros_text = " Standout strengths: " + ", ".join(f"{k} ({int(v)})" for k, v in recommendation["pros"]) + "."
    cons_text = ""
    if recommendation.get("cons"):
        cons_text = " Watch-outs: " + ", ".join(f"{k} ({int(v)})" for k, v in recommendation["cons"]) + "."

    disclaimer = (
        "These are model-derived signals based on historical financials and "
        "simplified assumptions; they are NOT investment advice. Real-world "
        "decisions should account for management guidance, regulatory shifts, "
        "competitive dynamics, and your own risk tolerance."
    )

    return {"headline": headline, "summary": summary + pros_text + cons_text, "disclaimer": disclaimer}
