"""
QuantVista AI - Multi-factor Scoring & Confidence
=================================================
Five factor sub-scores in [0, 100]: Value, Growth, Quality, Risk, Momentum.
Composite is a sector-weighted blend. Confidence is a separate signal that
measures factor agreement + data completeness + sub-score coverage, clamped
to [0.35, 0.92] so it never reads as fake certainty.
"""

from __future__ import annotations
from statistics import pstdev
from typing import Any, Dict, List, Optional

import pandas as pd

from .sector_classifier import profile_for, SectorProfile


def _clip(x: float, lo: float = 0, hi: float = 100) -> float:
    return max(lo, min(hi, x))


def _linear(value: Optional[float], lo: float, hi: float, invert: bool = False) -> Optional[float]:
    if value is None:
        return None
    if hi == lo:
        return 50.0
    pct = max(0.0, min(1.0, (value - lo) / (hi - lo)))
    return _clip((1.0 - pct) * 100 if invert else pct * 100)


def _avg_present(xs: List[Optional[float]]) -> Optional[float]:
    present = [x for x in xs if x is not None]
    return None if not present else sum(present) / len(present)


def score_value(analysis, rel, dcf, profile: SectorProfile) -> Optional[float]:
    parts: List[Optional[float]] = []

    def _mult_score(node, anchor):
        v = node.get("value")
        if v is None or v <= 0: return None
        ratio = v / anchor
        if ratio <= 0.5: return 90
        if ratio >= 2.0: return 10
        if ratio <= 1.0: return 50 + (1.0 - ratio) / 0.5 * 40
        return 50 - (ratio - 1.0) / 1.0 * 40

    parts.append(_mult_score(rel.get("pe", {}),        profile.typical_pe))
    parts.append(_mult_score(rel.get("ev_ebitda", {}), profile.typical_ev_ebitda))
    parts.append(_mult_score(rel.get("pb", {}),        3.5))
    parts.append(_mult_score(rel.get("ps", {}),        5.0))

    if dcf and dcf.get("upside") is not None:
        parts.append(_clip(50 + dcf["upside"] * 100))
    return _avg_present(parts)


def score_growth(analysis: Dict[str, Any]) -> Optional[float]:
    return _avg_present([
        _linear(analysis.get("revenue_yoy"),       -0.10, 0.30),
        _linear(analysis.get("revenue_cagr_3y"),   -0.05, 0.25),
        _linear(analysis.get("earnings_yoy"),      -0.20, 0.40),
        _linear(analysis.get("earnings_cagr_3y"),  -0.10, 0.30),
        _linear(analysis.get("ebitda_yoy"),        -0.10, 0.30),
    ])


def score_quality(analysis: Dict[str, Any]) -> Optional[float]:
    return _avg_present([
        _linear(analysis.get("roe"),               0.05, 0.30),
        _linear(analysis.get("roce"),              0.05, 0.30),
        _linear(analysis.get("operating_margin"),  0.05, 0.30),
        _linear(analysis.get("net_margin"),        0.02, 0.25),
        _linear(analysis.get("fcf_margin"),        0.0,  0.25),
        _linear(analysis.get("cfo_to_ni"),         0.7,  1.5),
    ])


def score_risk(analysis, overview, profile: SectorProfile) -> Optional[float]:
    parts: List[Optional[float]] = []
    if not profile.debt_is_structural:
        parts.append(_linear(analysis.get("debt_to_equity"),     0.0, 2.0, invert=True))
        parts.append(_linear(analysis.get("net_debt_to_ebitda"), -1.0, 4.0, invert=True))
    parts.append(_linear(analysis.get("current_ratio"),          0.8, 2.5))
    parts.append(_linear(analysis.get("earnings_volatility"),    0.05, 1.5, invert=True))
    parts.append(_linear(analysis.get("revenue_volatility"),     0.05, 0.6, invert=True))
    parts.append(_linear(overview.get("beta"),                   0.5, 1.8, invert=True))
    return _avg_present(parts)


def score_momentum(history) -> Optional[float]:
    if history is None or getattr(history, "empty", True) or "Close" not in history.columns:
        return None
    closes = history["Close"].dropna()
    if len(closes) < 30:
        return None
    last = closes.iloc[-1]
    parts = []
    for window in (126, 252):
        if len(closes) >= window + 1:
            prior = closes.iloc[-(window + 1)]
            if prior > 0:
                parts.append(_linear((last - prior) / prior, -0.30, 0.50))
    return None if not parts else sum(parts) / len(parts)


FACTOR_KEYS = ["value", "growth", "quality", "risk", "momentum"]
BASE_WEIGHTS = {"value": 0.25, "growth": 0.25, "quality": 0.25, "risk": 0.15, "momentum": 0.10}


def compute(overview, analysis, rel, dcf, history, sector: str) -> Dict[str, Any]:
    profile = profile_for(sector)
    subs = {
        "value":    score_value(analysis, rel, dcf, profile),
        "growth":   score_growth(analysis),
        "quality":  score_quality(analysis),
        "risk":     score_risk(analysis, overview, profile),
        "momentum": score_momentum(history),
    }

    weights = {
        "value":    BASE_WEIGHTS["value"]    * profile.value_weight,
        "growth":   BASE_WEIGHTS["growth"]   * profile.growth_weight,
        "quality":  BASE_WEIGHTS["quality"]  * profile.quality_weight,
        "risk":     BASE_WEIGHTS["risk"]     * profile.risk_weight,
        "momentum": BASE_WEIGHTS["momentum"],
    }
    eff = {k: w for k, w in weights.items() if subs.get(k) is not None}
    total_w = sum(eff.values()) or 1.0
    composite = sum(subs[k] * (eff[k] / total_w) for k in eff)

    # Confidence
    fundamentals_check = [
        analysis.get("revenue_yoy"), analysis.get("earnings_yoy"),
        analysis.get("roe"), analysis.get("debt_to_equity"),
        analysis.get("operating_margin"), analysis.get("fcf"),
    ]
    completeness = sum(1 for v in fundamentals_check if v is not None) / len(fundamentals_check)

    present_subs = [v for v in subs.values() if v is not None]
    if len(present_subs) >= 2:
        spread = pstdev(present_subs)
        agreement = max(0.0, 1.0 - spread / 35.0)
    else:
        agreement = 0.3

    coverage = len(present_subs) / len(FACTOR_KEYS)

    raw = 0.45 * agreement + 0.30 * completeness + 0.25 * coverage
    confidence = round(0.35 + raw * (0.92 - 0.35), 3)

    reasons: List[str] = []
    if completeness >= 0.8:
        reasons.append("Core financials are well populated across the latest filings.")
    elif completeness < 0.5:
        reasons.append("Several core financial fields are missing, which lowers confidence.")
    if agreement >= 0.7:
        reasons.append("The five factor sub-scores broadly agree on direction.")
    elif agreement < 0.4:
        reasons.append("Factor sub-scores disagree significantly, which lowers confidence.")
    if coverage < 0.6:
        reasons.append("Some factors could not be computed and are excluded from the composite.")

    if   composite >= 70: verdict = "Likely Undervalued"
    elif composite >= 55: verdict = "Modestly Undervalued"
    elif composite >= 45: verdict = "Fairly Valued"
    elif composite >= 30: verdict = "Modestly Overvalued"
    else:                  verdict = "Likely Overvalued"

    return {
        "sub_scores": subs,
        "weights_applied": eff,
        "composite": round(composite, 1),
        "verdict": verdict,
        "confidence": confidence,
        "confidence_reasons": reasons,
        "completeness": round(completeness, 2),
        "agreement": round(agreement, 2),
        "coverage": round(coverage, 2),
    }
