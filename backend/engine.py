"""
QuantVista AI - Orchestration layer
===================================
engine.analyze(query) -> a single bundle dict consumed by the UI.
"""

from __future__ import annotations
from typing import Any, Dict, List, Optional

from . import data_fetch, financial_analysis, valuation, scoring, recommendation, ai_explainer
from .sector_classifier import classify, profile_for
from .universe import peers, resolve


def analyze(query: str, with_peers: bool = True, peer_limit: int = 5) -> Optional[Dict[str, Any]]:
    stock = resolve(query)
    if not stock:
        return None

    pkg = data_fetch.bundle(query) or {}
    overview = pkg.get("overview") or {}
    history = pkg.get("history")
    fundamentals = pkg.get("fundamentals") or {}

    sector = classify(query, overview.get("yf_sector"), overview.get("yf_industry"))
    analysis = financial_analysis.analyze(overview, fundamentals)
    rel = valuation.relative_multiples(overview, sector)
    dcf = valuation.simple_dcf(overview, analysis, sector)
    score = scoring.compute(overview, analysis, rel, dcf, history, sector)
    rec = recommendation.generate(score, analysis, rel, dcf)
    narrative = ai_explainer.explain(overview, analysis, rel, dcf, score, rec, sector)

    peer_rows: List[Dict[str, Any]] = []
    if with_peers:
        peer_stocks = peers(sector, exclude=stock.ticker)[:peer_limit]
        peer_overviews = []
        for p in peer_stocks:
            o = data_fetch.get_overview(p.ticker)
            if o:
                peer_overviews.append(o)
        if overview:
            peer_overviews.insert(0, overview)
        peer_rows = valuation.peer_table(stock.ticker, sector, peer_overviews)

    return {
        "query": query,
        "stock": stock,
        "sector": sector,
        "sector_profile": profile_for(sector),
        "overview": overview,
        "history": history,
        "analysis": analysis,
        "relative_multiples": rel,
        "dcf": dcf,
        "scoring": score,
        "recommendation": rec,
        "narrative": narrative,
        "peers": peer_rows,
    }
