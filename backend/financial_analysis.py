"""
QuantVista AI - Financial Analysis
==================================
Pure functions that turn the `fundamentals` dict into derived ratios, growth rates,
margins, returns, leverage, cash-flow, and stability metrics. All helpers tolerate
missing data by returning None.
"""

from __future__ import annotations
from statistics import pstdev
from typing import Any, Dict, List, Optional


def _safe_div(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None or b in (None, 0):
        return None
    try:
        return a / b
    except Exception:
        return None


def _pct_change(latest: Optional[float], prior: Optional[float]) -> Optional[float]:
    if latest is None or prior is None or prior == 0:
        return None
    return (latest - prior) / abs(prior)


def _cagr(series: List[float]) -> Optional[float]:
    xs = [v for v in series if v is not None]
    if len(xs) < 2:
        return None
    end, start = xs[0], xs[-1]
    if start is None or start == 0:
        return None
    if (end >= 0) != (start >= 0):
        return None
    n = len(xs) - 1
    try:
        return (abs(end) / abs(start)) ** (1 / n) - 1
    except Exception:
        return None


def _volatility(series: List[float]) -> Optional[float]:
    xs = [v for v in series if v is not None]
    if len(xs) < 3:
        return None
    yoy = []
    for i in range(len(xs) - 1):
        d = _pct_change(xs[i], xs[i + 1])
        if d is not None:
            yoy.append(d)
    if len(yoy) < 2:
        return None
    try:
        return pstdev(yoy)
    except Exception:
        return None


def analyze(overview: Dict[str, Any], fundamentals: Dict[str, Any]) -> Dict[str, Any]:
    rev = fundamentals.get("revenue", [])
    ebitda = fundamentals.get("ebitda", [])
    op_inc = fundamentals.get("operating_income", [])
    ni = fundamentals.get("net_income", [])
    gross = fundamentals.get("gross_profit", [])
    cfo = fundamentals.get("cfo", [])
    fcf = fundamentals.get("fcf", [])
    capex = fundamentals.get("capex", [])

    equity = fundamentals.get("total_equity", [])
    debt = fundamentals.get("total_debt", [])
    assets = fundamentals.get("total_assets", [])
    ca = fundamentals.get("current_assets", [])
    cl = fundamentals.get("current_liabilities", [])
    cash = fundamentals.get("cash", [])
    ebit = fundamentals.get("ebit", []) or op_inc

    rev_latest = rev[0] if rev else None
    ni_latest = ni[0] if ni else None
    eq_latest = equity[0] if equity else None
    debt_latest = debt[0] if debt else None
    assets_latest = assets[0] if assets else None

    # Growth
    rev_yoy = _pct_change(rev[0] if rev else None, rev[1] if len(rev) > 1 else None)
    rev_3y_cagr = _cagr(rev[:4]) if rev else None
    ni_yoy = _pct_change(ni[0] if ni else None, ni[1] if len(ni) > 1 else None)
    ni_3y_cagr = _cagr(ni[:4]) if ni else None
    ebitda_yoy = _pct_change(ebitda[0] if ebitda else None, ebitda[1] if len(ebitda) > 1 else None)
    if rev_yoy is None:
        rev_yoy = overview.get("revenue_growth")
    if ni_yoy is None:
        ni_yoy = overview.get("earnings_growth")

    # Margins
    gross_margin = _safe_div(gross[0] if gross else None, rev_latest) if rev_latest else overview.get("gross_margin")
    op_margin = _safe_div(op_inc[0] if op_inc else None, rev_latest) if rev_latest else overview.get("operating_margin")
    ebitda_margin = _safe_div(ebitda[0] if ebitda else None, rev_latest) if rev_latest else overview.get("ebitda_margin")
    net_margin = _safe_div(ni_latest, rev_latest) if rev_latest else overview.get("profit_margin")

    # Returns
    roe = _safe_div(ni_latest, eq_latest) if (ni_latest is not None and eq_latest) else overview.get("roe")
    roa = _safe_div(ni_latest, assets_latest) if (ni_latest is not None and assets_latest) else overview.get("roa")
    cap_employed = None
    if assets_latest is not None and (cl[0] if cl else None) is not None:
        cap_employed = assets_latest - cl[0]
    roce = _safe_div(ebit[0] if ebit else None, cap_employed)

    # Leverage
    debt_to_equity = _safe_div(debt_latest, eq_latest) if (debt_latest is not None and eq_latest) else overview.get("debt_to_equity")
    if debt_to_equity is not None and debt_to_equity > 5:
        debt_to_equity = debt_to_equity / 100  # yfinance sometimes reports as percent
    net_debt = None
    if debt_latest is not None and (cash[0] if cash else None) is not None:
        net_debt = debt_latest - cash[0]
    net_debt_to_ebitda = _safe_div(net_debt, ebitda[0] if ebitda else None)
    current_ratio = _safe_div(ca[0] if ca else None, cl[0] if cl else None) or overview.get("current_ratio")

    # Cash flow
    fcf_latest = fcf[0] if fcf else overview.get("free_cashflow")
    cfo_latest = cfo[0] if cfo else overview.get("operating_cashflow")
    fcf_margin = _safe_div(fcf_latest, rev_latest)
    cfo_to_ni = _safe_div(cfo_latest, ni_latest)
    capex_intensity = _safe_div(abs(capex[0]) if capex else None, rev_latest)

    # Stability
    rev_vol = _volatility(rev) if rev else None
    ni_vol = _volatility(ni) if ni else None
    margin_vol = _volatility([_safe_div(ni[i], rev[i]) for i in range(min(len(rev), len(ni)))]) if rev and ni else None

    return {
        "revenue_yoy": rev_yoy,
        "revenue_cagr_3y": rev_3y_cagr,
        "earnings_yoy": ni_yoy,
        "earnings_cagr_3y": ni_3y_cagr,
        "ebitda_yoy": ebitda_yoy,
        "gross_margin": gross_margin,
        "operating_margin": op_margin,
        "ebitda_margin": ebitda_margin,
        "net_margin": net_margin,
        "roe": roe,
        "roa": roa,
        "roce": roce,
        "debt_to_equity": debt_to_equity,
        "net_debt": net_debt,
        "net_debt_to_ebitda": net_debt_to_ebitda,
        "current_ratio": current_ratio,
        "fcf": fcf_latest,
        "cfo": cfo_latest,
        "fcf_margin": fcf_margin,
        "cfo_to_ni": cfo_to_ni,
        "capex_intensity": capex_intensity,
        "revenue_volatility": rev_vol,
        "earnings_volatility": ni_vol,
        "margin_volatility": margin_vol,
        "_revenue_series": rev,
        "_net_income_series": ni,
        "_ebitda_series": ebitda,
        "_fcf_series": fcf,
    }
