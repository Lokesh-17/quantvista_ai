"""
QuantVista AI - Valuation Engine
================================
Two-stage simplified DCF + peer-relative multiples + peer comp table.
"""

from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional

from .sector_classifier import profile_for


@dataclass
class DCFAssumptions:
    base_fcf: float
    fcf_growth_high: float = 0.10
    fcf_growth_terminal: float = 0.04
    discount_rate: float = 0.115
    high_years: int = 5
    shares_outstanding: Optional[float] = None
    net_debt: float = 0.0
    cash: float = 0.0


def _autotune(sector: str, analysis: Dict[str, Any]) -> Dict[str, float]:
    rev_cagr = analysis.get("revenue_cagr_3y")
    ni_cagr = analysis.get("earnings_cagr_3y")
    if rev_cagr is None: rev_cagr = 0.10
    if ni_cagr is None:  ni_cagr = rev_cagr
    high_growth = max(min((rev_cagr * 0.5 + ni_cagr * 0.5), 0.25), 0.02)

    base_wacc = 0.105
    if sector in {"Internet", "Realty"}: base_wacc = 0.135
    elif sector in {"Metals", "Energy"}: base_wacc = 0.12
    elif sector in {"FMCG", "IT", "Utilities"}: base_wacc = 0.10

    terminal = 0.045 if sector in {"FMCG", "Consumer", "IT"} else 0.04
    return {"high_growth": high_growth, "terminal": terminal, "discount": base_wacc}


def simple_dcf(overview: Dict[str, Any], analysis: Dict[str, Any], sector: str) -> Optional[Dict[str, Any]]:
    base_fcf = analysis.get("fcf") or overview.get("free_cashflow")
    if base_fcf is None or base_fcf <= 0:
        return None

    shares = overview.get("shares_outstanding")
    cash = overview.get("total_cash") or 0
    debt = overview.get("total_debt") or 0
    net_debt = (debt or 0) - (cash or 0)

    tune = _autotune(sector, analysis)
    a = DCFAssumptions(
        base_fcf=base_fcf,
        fcf_growth_high=tune["high_growth"],
        fcf_growth_terminal=tune["terminal"],
        discount_rate=tune["discount"],
        shares_outstanding=shares, net_debt=net_debt, cash=cash or 0,
    )

    flows, fcf = [], a.base_fcf
    for year in range(1, a.high_years + 1):
        fcf = fcf * (1 + a.fcf_growth_high)
        flows.append(fcf / ((1 + a.discount_rate) ** year))

    if a.discount_rate <= a.fcf_growth_terminal:
        return None
    terminal_fcf = fcf * (1 + a.fcf_growth_terminal)
    tv = terminal_fcf / (a.discount_rate - a.fcf_growth_terminal)
    tv_discounted = tv / ((1 + a.discount_rate) ** a.high_years)

    enterprise_value = sum(flows) + tv_discounted
    equity_value = enterprise_value - net_debt

    intrinsic_per_share = upside = None
    if shares and shares > 0:
        intrinsic_per_share = equity_value / shares
        current = overview.get("current_price")
        if current and current > 0:
            upside = (intrinsic_per_share - current) / current

    return {
        "assumptions": asdict(a),
        "enterprise_value": enterprise_value,
        "equity_value": equity_value,
        "intrinsic_per_share": intrinsic_per_share,
        "current_price": overview.get("current_price"),
        "upside": upside,
        "stage1_pv": sum(flows),
        "terminal_pv": tv_discounted,
    }


def _band_signal(value: Optional[float], typical: float) -> Optional[str]:
    if value is None or value <= 0:
        return None
    if value < typical * 0.7: return "cheap"
    if value > typical * 1.3: return "rich"
    return "fair"


def relative_multiples(overview: Dict[str, Any], sector: str) -> Dict[str, Any]:
    p = profile_for(sector)
    pe = overview.get("trailing_pe")
    fwd_pe = overview.get("forward_pe")
    pb = overview.get("price_to_book")
    ps = overview.get("price_to_sales")
    ev_ebitda = overview.get("ev_to_ebitda")
    return {
        "pe":         {"value": pe,        "typical": p.typical_pe,        "signal": _band_signal(pe, p.typical_pe)},
        "forward_pe": {"value": fwd_pe,    "typical": p.typical_pe,        "signal": _band_signal(fwd_pe, p.typical_pe)},
        "ev_ebitda":  {"value": ev_ebitda, "typical": p.typical_ev_ebitda, "signal": _band_signal(ev_ebitda, p.typical_ev_ebitda)},
        "pb":         {"value": pb,        "typical": 3.5,                 "signal": _band_signal(pb, 3.5)},
        "ps":         {"value": ps,        "typical": 5.0,                 "signal": _band_signal(ps, 5.0)},
    }


def peer_table(stock_ticker: str, sector: str, peer_overviews: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows = []
    for o in peer_overviews:
        if not o:
            continue
        rows.append({
            "ticker": o.get("ticker"),
            "name": o.get("name"),
            "market_cap": o.get("market_cap"),
            "pe": o.get("trailing_pe"),
            "ev_ebitda": o.get("ev_to_ebitda"),
            "pb": o.get("price_to_book"),
            "ps": o.get("price_to_sales"),
            "roe": o.get("roe"),
            "op_margin": o.get("operating_margin"),
            "rev_growth": o.get("revenue_growth"),
            "is_subject": o.get("ticker") == stock_ticker,
        })
    return rows
