"""
QuantVista AI - Recommendation Engine
=====================================
Maps composite score + confidence + risk into Strong Buy / Buy / Hold / Avoid.
Confidence-gated and risk-capped: high-composite + low-confidence calls are demoted.
"""

from __future__ import annotations
from typing import Any, Dict, Optional


def _top_subs(subs, n=2, descending=True):
    items = [(k, v) for k, v in subs.items() if v is not None]
    items.sort(key=lambda x: x[1], reverse=descending)
    return items[:n]


def generate(scoring, analysis, rel, dcf) -> Dict[str, Any]:
    composite = scoring.get("composite", 0)
    confidence = scoring.get("confidence", 0.5)
    subs = scoring.get("sub_scores", {})

    if composite >= 72:   label, tone = "Strong Buy", "bullish"
    elif composite >= 58: label, tone = "Buy", "constructive"
    elif composite >= 42: label, tone = "Hold", "neutral"
    else:                  label, tone = "Avoid", "cautious"

    if confidence < 0.55 and label in {"Strong Buy", "Buy"}:
        label = "Buy" if label == "Strong Buy" else "Hold"
        tone = "conviction-limited"

    risk = subs.get("risk")
    if risk is not None and risk < 25 and label in {"Strong Buy", "Buy"}:
        label, tone = "Hold", "risk-adjusted"

    pros = [(k, v) for k, v in _top_subs(subs, 3, True) if v is not None and v >= 60]
    cons = [(k, v) for k, v in _top_subs(subs, 3, False) if v is not None and v <= 40]

    return {
        "label": label, "tone": tone,
        "composite": composite, "confidence": confidence,
        "pros": pros, "cons": cons,
    }
