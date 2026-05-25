"""
Sector classifier for QuantVista AI.

Prefers the curated taxonomy in `universe.UNIVERSE`. Falls back to a coarse keyword map
over the Yahoo Finance sector/industry string. Each canonical sector has a profile of
factor weights and indicative valuation bands used by the scoring engine.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Optional

from .universe import resolve


@dataclass(frozen=True)
class SectorProfile:
    name: str
    value_weight: float = 1.0
    growth_weight: float = 1.0
    quality_weight: float = 1.0
    risk_weight: float = 1.0
    typical_pe: float = 22.0
    typical_ev_ebitda: float = 14.0
    debt_is_structural: bool = False
    description: str = ""


SECTOR_PROFILES: Dict[str, SectorProfile] = {
    "IT":             SectorProfile("IT",             0.9, 1.0, 1.2, 0.9, 28, 18, False,
                                    "Indian IT services — capital-light, dollar-revenue, margin-driven."),
    "Internet":       SectorProfile("Internet",       0.7, 1.4, 0.9, 1.3, 60, 35, False,
                                    "New-age internet — growth-priority, often pre-profit. Use with care."),
    "Banking":        SectorProfile("Banking",        1.1, 0.9, 1.1, 1.0, 16, 12, True,
                                    "Banks — read P/B and ROE over P/E. Debt is the product, not a flaw."),
    "Financials":     SectorProfile("Financials",     1.0, 1.0, 1.1, 1.0, 22, 14, True,
                                    "NBFCs, AMCs and insurers — quality of book matters more than absolute leverage."),
    "FMCG":           SectorProfile("FMCG",           0.8, 0.9, 1.3, 0.8, 50, 28, False,
                                    "Consumer staples — premium multiples reward consistency, not growth bursts."),
    "Pharma":         SectorProfile("Pharma",         1.0, 1.0, 1.1, 1.0, 30, 18, False,
                                    "Pharma — R&D-heavy, regulatory risk; ROCE and pipeline matter."),
    "Auto":           SectorProfile("Auto",           1.1, 1.0, 1.0, 1.1, 22, 12, False,
                                    "Auto OEMs — cyclical; mind the cycle when reading P/E."),
    "Energy":         SectorProfile("Energy",         1.2, 0.9, 0.9, 1.0, 12, 8,  False,
                                    "Oil & gas — commodity-linked earnings; absolute P/E understates risk."),
    "Metals":         SectorProfile("Metals",         1.2, 0.9, 0.8, 1.1, 10, 7,  False,
                                    "Metals & mining — deep cyclicals; P/B and EV/EBITDA over P/E."),
    "Cement":         SectorProfile("Cement",         1.0, 1.0, 1.0, 1.0, 25, 15, False,
                                    "Cement — capex cycle and utilization drive the next move."),
    "Telecom":        SectorProfile("Telecom",        1.0, 1.0, 0.9, 1.1, 35, 10, False,
                                    "Telecom — high capex, ARPU-driven; net debt is the swing factor."),
    "Utilities":      SectorProfile("Utilities",      1.1, 0.8, 1.0, 0.9, 18, 11, True,
                                    "Power utilities — regulated returns; cash flow stability matters most."),
    "Consumer":       SectorProfile("Consumer",       0.9, 1.0, 1.2, 0.9, 45, 25, False,
                                    "Consumer discretionary & durables — pricing power + brand premium."),
    "Infrastructure": SectorProfile("Infrastructure", 1.0, 1.0, 1.0, 1.1, 25, 16, False,
                                    "Infra & cap-goods — order book visibility + execution drive multiples."),
    "Realty":         SectorProfile("Realty",         1.1, 1.0, 0.9, 1.2, 30, 18, False,
                                    "Realty — sales bookings + balance-sheet de-leveraging dominate."),
    "Chemicals":      SectorProfile("Chemicals",      1.0, 1.1, 1.0, 1.0, 28, 16, False,
                                    "Specialty chemicals — capacity ramps and US/EU client wins drive growth."),
    "Unclassified":   SectorProfile("Unclassified",   1.0, 1.0, 1.0, 1.0, 22, 14, False,
                                    "Unclassified — generic averages used."),
}


_YF_HINTS = {
    "Technology": "IT",
    "Information Technology": "IT",
    "Software": "IT",
    "Communication Services": "Telecom",
    "Financial Services": "Financials",
    "Bank": "Banking",
    "Insurance": "Financials",
    "Healthcare": "Pharma",
    "Consumer Defensive": "FMCG",
    "Consumer Cyclical": "Consumer",
    "Industrials": "Infrastructure",
    "Basic Materials": "Metals",
    "Energy": "Energy",
    "Utilities": "Utilities",
    "Real Estate": "Realty",
}


def classify(query: str, yf_sector: Optional[str] = None, yf_industry: Optional[str] = None) -> str:
    stock = resolve(query)
    if stock:
        return stock.sector
    blob = " ".join(filter(None, [yf_sector or "", yf_industry or ""])).lower()
    for needle, bucket in _YF_HINTS.items():
        if needle.lower() in blob:
            return bucket
    return "Unclassified"


def profile_for(sector: str) -> SectorProfile:
    return SECTOR_PROFILES.get(sector, SECTOR_PROFILES["Unclassified"])
