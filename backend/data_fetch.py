"""
QuantVista AI - Data Fetch Layer
================================
Thin, defensive wrapper around yfinance. Resolves names/aliases, pulls overview,
price history, and statements, and normalizes them into stable dicts. Missing fields
become None instead of raising.
"""

from __future__ import annotations
import logging
import math
from functools import lru_cache
from typing import Any, Dict, List, Optional

import pandas as pd

try:
    import yfinance as yf
except Exception:
    yf = None  # type: ignore

# Silence yfinance's HTTP-error spam (404s for delisted/renamed symbols are expected
# and handled gracefully downstream).
for _name in ("yfinance", "peewee", "urllib3"):
    logging.getLogger(_name).setLevel(logging.CRITICAL)

from .universe import resolve


def _safe(v: Any) -> Optional[float]:
    if v is None:
        return None
    try:
        f = float(v)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except (TypeError, ValueError):
        return None


def _row(df: Optional[pd.DataFrame], candidates: List[str]) -> Optional[pd.Series]:
    if df is None or df.empty:
        return None
    idx_lower = {str(i).lower(): i for i in df.index}
    for c in candidates:
        key = c.lower()
        if key in idx_lower:
            return df.loc[idx_lower[key]]
    for c in candidates:
        key = c.lower()
        for low, orig in idx_lower.items():
            if key in low:
                return df.loc[orig]
    return None


def _series_values(series: Optional[pd.Series]) -> List[float]:
    if series is None or series.empty:
        return []
    out = []
    for v in series.values:
        f = _safe(v)
        if f is not None:
            out.append(f)
    return out


@lru_cache(maxsize=256)
def _yf_ticker(symbol: str):
    if yf is None:
        raise RuntimeError("yfinance is not installed. Run: pip install yfinance")
    return yf.Ticker(symbol)


def get_overview(query: str) -> Optional[Dict[str, Any]]:
    stock = resolve(query)
    if not stock:
        return None
    t = _yf_ticker(stock.ticker)
    try:
        info = t.info or {}
    except Exception:
        info = {}
    return {
        "name": stock.name,
        "ticker": stock.ticker,
        "sector": stock.sector,
        "yf_sector": info.get("sector"),
        "yf_industry": info.get("industry"),
        "currency": info.get("currency") or "INR",
        "country": info.get("country"),
        "long_name": info.get("longName") or stock.name,
        "summary": info.get("longBusinessSummary"),
        "website": info.get("website"),
        "market_cap": _safe(info.get("marketCap")),
        "enterprise_value": _safe(info.get("enterpriseValue")),
        "current_price": _safe(info.get("currentPrice") or info.get("regularMarketPrice")),
        "previous_close": _safe(info.get("previousClose")),
        "day_high": _safe(info.get("dayHigh")),
        "day_low": _safe(info.get("dayLow")),
        "fifty_two_week_high": _safe(info.get("fiftyTwoWeekHigh")),
        "fifty_two_week_low": _safe(info.get("fiftyTwoWeekLow")),
        "beta": _safe(info.get("beta")),
        "trailing_pe": _safe(info.get("trailingPE")),
        "forward_pe": _safe(info.get("forwardPE")),
        "price_to_book": _safe(info.get("priceToBook")),
        "price_to_sales": _safe(info.get("priceToSalesTrailing12Months")),
        "ev_to_ebitda": _safe(info.get("enterpriseToEbitda")),
        "ev_to_revenue": _safe(info.get("enterpriseToRevenue")),
        "dividend_yield": _safe(info.get("dividendYield")),
        "shares_outstanding": _safe(info.get("sharesOutstanding")),
        "trailing_eps": _safe(info.get("trailingEps")),
        "roe": _safe(info.get("returnOnEquity")),
        "roa": _safe(info.get("returnOnAssets")),
        "profit_margin": _safe(info.get("profitMargins")),
        "operating_margin": _safe(info.get("operatingMargins")),
        "ebitda_margin": _safe(info.get("ebitdaMargins")),
        "gross_margin": _safe(info.get("grossMargins")),
        "revenue_growth": _safe(info.get("revenueGrowth")),
        "earnings_growth": _safe(info.get("earningsGrowth")),
        "debt_to_equity": _safe(info.get("debtToEquity")),
        "current_ratio": _safe(info.get("currentRatio")),
        "free_cashflow": _safe(info.get("freeCashflow")),
        "operating_cashflow": _safe(info.get("operatingCashflow")),
        "total_revenue": _safe(info.get("totalRevenue")),
        "ebitda": _safe(info.get("ebitda")),
        "total_cash": _safe(info.get("totalCash")),
        "total_debt": _safe(info.get("totalDebt")),
        "recommendation_yf": info.get("recommendationKey"),
        "target_mean_price": _safe(info.get("targetMeanPrice")),
    }


def get_price_history(ticker: str, period: str = "5y") -> Optional[pd.DataFrame]:
    try:
        t = _yf_ticker(ticker)
        df = t.history(period=period, auto_adjust=True)
        if df is None or df.empty:
            return None
        return df.rename(columns=str.title)
    except Exception:
        return None


def get_statements(ticker: str) -> Dict[str, Optional[pd.DataFrame]]:
    try:
        t = _yf_ticker(ticker)
    except Exception:
        return {"income": None, "balance": None, "cashflow": None}

    def _safe_df(attr_names):
        for a in attr_names:
            try:
                df = getattr(t, a, None)
                if isinstance(df, pd.DataFrame) and not df.empty:
                    return df
            except Exception:
                continue
        return None

    return {
        "income":   _safe_df(["financials", "income_stmt"]),
        "balance":  _safe_df(["balance_sheet", "balancesheet"]),
        "cashflow": _safe_df(["cashflow", "cash_flow"]),
    }


def extract_fundamentals(statements: Dict[str, Optional[pd.DataFrame]]) -> Dict[str, Any]:
    inc, bal, cfs = statements["income"], statements["balance"], statements["cashflow"]

    revenue   = _row(inc, ["Total Revenue", "TotalRevenue", "Revenue"])
    gross     = _row(inc, ["Gross Profit", "GrossProfit"])
    op_income = _row(inc, ["Operating Income", "OperatingIncome", "Total Operating Income As Reported"])
    ebit      = _row(inc, ["EBIT", "Ebit"])
    ebitda    = _row(inc, ["EBITDA", "Ebitda", "Normalized EBITDA"])
    net_inc   = _row(inc, ["Net Income", "NetIncome", "Net Income Common Stockholders"])
    int_exp   = _row(inc, ["Interest Expense", "InterestExpense"])
    tax       = _row(inc, ["Tax Provision", "Income Tax Expense"])
    pretax    = _row(inc, ["Pretax Income", "Income Before Tax"])

    total_assets = _row(bal, ["Total Assets", "TotalAssets"])
    total_liab   = _row(bal, ["Total Liabilities Net Minority Interest", "Total Liab", "Total Liabilities"])
    equity       = _row(bal, ["Stockholders Equity", "Total Stockholder Equity", "Common Stock Equity"])
    debt         = _row(bal, ["Total Debt", "TotalDebt"])
    ca           = _row(bal, ["Current Assets", "Total Current Assets"])
    cl           = _row(bal, ["Current Liabilities", "Total Current Liabilities"])
    cash         = _row(bal, ["Cash And Cash Equivalents", "Cash"])

    cfo   = _row(cfs, ["Operating Cash Flow", "Total Cash From Operating Activities", "Cash Flow From Continuing Operating Activities"])
    capex = _row(cfs, ["Capital Expenditure", "Capital Expenditures"])
    fcf   = _row(cfs, ["Free Cash Flow", "FreeCashFlow"])

    sv = _series_values
    rev_s, ni_s, ebitda_s, op_s = sv(revenue), sv(net_inc), sv(ebitda), sv(op_income)
    cfo_s, capex_s, fcf_s = sv(cfo), sv(capex), sv(fcf)

    if not fcf_s and cfo_s and capex_s:
        n = min(len(cfo_s), len(capex_s))
        fcf_s = [cfo_s[i] + capex_s[i] for i in range(n)]  # capex is negative on Yahoo

    return {
        "revenue": rev_s,
        "gross_profit": sv(gross),
        "operating_income": op_s,
        "ebit": sv(ebit),
        "ebitda": ebitda_s,
        "net_income": ni_s,
        "interest_expense": sv(int_exp),
        "tax": sv(tax),
        "pretax_income": sv(pretax),
        "total_assets": sv(total_assets),
        "total_liabilities": sv(total_liab),
        "total_equity": sv(equity),
        "total_debt": sv(debt),
        "current_assets": sv(ca),
        "current_liabilities": sv(cl),
        "cash": sv(cash),
        "cfo": cfo_s,
        "capex": capex_s,
        "fcf": fcf_s,
    }


def bundle(query: str) -> Optional[Dict[str, Any]]:
    stock = resolve(query)
    if not stock:
        return None
    return {
        "stock": stock,
        "overview": get_overview(query) or {},
        "history": get_price_history(stock.ticker),
        "statements": (s := get_statements(stock.ticker)),
        "fundamentals": extract_fundamentals(s),
    }
