"""
Curated universe of 110+ Indian listed stocks.
Maps human names + common aliases -> Yahoo Finance tickers + canonical sector.
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass(frozen=True)
class Stock:
    name: str
    ticker: str          # Yahoo Finance ticker (.NS preferred)
    sector: str
    aliases: tuple = ()


UNIVERSE: List[Stock] = [
    # ---------------- IT / Tech Services ----------------
    Stock("Tata Consultancy Services", "TCS.NS", "IT", ("tcs",)),
    Stock("Infosys", "INFY.NS", "IT", ("infy",)),
    Stock("Wipro", "WIPRO.NS", "IT"),
    Stock("HCL Technologies", "HCLTECH.NS", "IT", ("hcl",)),
    Stock("Tech Mahindra", "TECHM.NS", "IT", ("techm",)),
    Stock("LTIMindtree", "LTIM.NS", "IT", ("ltim", "lti")),
    Stock("Persistent Systems", "PERSISTENT.NS", "IT"),
    Stock("Coforge", "COFORGE.NS", "IT"),
    Stock("Mphasis", "MPHASIS.NS", "IT"),
    Stock("Oracle Financial Services", "OFSS.NS", "IT", ("ofss",)),

    # ---------------- Internet / New-Age ----------------
    Stock("Zomato", "ZOMATO.NS", "Internet"),
    Stock("Nykaa", "NYKAA.NS", "Internet", ("fsn",)),
    Stock("Paytm", "PAYTM.NS", "Internet", ("one97",)),
    Stock("PB Fintech (Policybazaar)", "POLICYBZR.NS", "Internet", ("policybazaar",)),
    Stock("Delhivery", "DELHIVERY.NS", "Internet"),
    Stock("CarTrade Tech", "CARTRADE.NS", "Internet"),
    Stock("IndiaMART", "INDIAMART.NS", "Internet"),
    Stock("Info Edge", "NAUKRI.NS", "Internet", ("naukri",)),

    # ---------------- Banks ----------------
    Stock("HDFC Bank", "HDFCBANK.NS", "Banking"),
    Stock("ICICI Bank", "ICICIBANK.NS", "Banking"),
    Stock("State Bank of India", "SBIN.NS", "Banking", ("sbi",)),
    Stock("Kotak Mahindra Bank", "KOTAKBANK.NS", "Banking", ("kotak",)),
    Stock("Axis Bank", "AXISBANK.NS", "Banking"),
    Stock("IndusInd Bank", "INDUSINDBK.NS", "Banking"),
    Stock("Bank of Baroda", "BANKBARODA.NS", "Banking", ("bob",)),
    Stock("Punjab National Bank", "PNB.NS", "Banking"),
    Stock("Federal Bank", "FEDERALBNK.NS", "Banking"),
    Stock("AU Small Finance Bank", "AUBANK.NS", "Banking"),
    Stock("IDFC First Bank", "IDFCFIRSTB.NS", "Banking"),

    # ---------------- NBFC / Financials ----------------
    Stock("Bajaj Finance", "BAJFINANCE.NS", "Financials"),
    Stock("Bajaj Finserv", "BAJAJFINSV.NS", "Financials"),
    Stock("Cholamandalam Investment", "CHOLAFIN.NS", "Financials", ("chola",)),
    Stock("Shriram Finance", "SHRIRAMFIN.NS", "Financials"),
    Stock("Muthoot Finance", "MUTHOOTFIN.NS", "Financials"),
    Stock("HDFC Asset Management", "HDFCAMC.NS", "Financials"),
    Stock("Life Insurance Corporation", "LICI.NS", "Financials", ("lic",)),
    Stock("SBI Life Insurance", "SBILIFE.NS", "Financials"),
    Stock("HDFC Life Insurance", "HDFCLIFE.NS", "Financials"),
    Stock("ICICI Prudential Life", "ICICIPRULI.NS", "Financials"),
    Stock("ICICI Lombard", "ICICIGI.NS", "Financials"),

    # ---------------- FMCG ----------------
    Stock("Hindustan Unilever", "HINDUNILVR.NS", "FMCG", ("hul",)),
    Stock("ITC", "ITC.NS", "FMCG"),
    Stock("Nestle India", "NESTLEIND.NS", "FMCG"),
    Stock("Britannia Industries", "BRITANNIA.NS", "FMCG"),
    Stock("Dabur India", "DABUR.NS", "FMCG"),
    Stock("Marico", "MARICO.NS", "FMCG"),
    Stock("Godrej Consumer Products", "GODREJCP.NS", "FMCG"),
    Stock("Colgate-Palmolive India", "COLPAL.NS", "FMCG", ("colgate",)),
    Stock("Tata Consumer Products", "TATACONSUM.NS", "FMCG"),
    Stock("United Spirits", "MCDOWELL-N.NS", "FMCG", ("mcdowell",)),
    Stock("Varun Beverages", "VBL.NS", "FMCG"),

    # ---------------- Pharma / Healthcare ----------------
    Stock("Sun Pharmaceutical", "SUNPHARMA.NS", "Pharma", ("sun pharma",)),
    Stock("Dr. Reddy's Laboratories", "DRREDDY.NS", "Pharma", ("drl",)),
    Stock("Cipla", "CIPLA.NS", "Pharma"),
    Stock("Divi's Laboratories", "DIVISLAB.NS", "Pharma", ("divis",)),
    Stock("Lupin", "LUPIN.NS", "Pharma"),
    Stock("Aurobindo Pharma", "AUROPHARMA.NS", "Pharma"),
    Stock("Torrent Pharmaceuticals", "TORNTPHARM.NS", "Pharma"),
    Stock("Zydus Lifesciences", "ZYDUSLIFE.NS", "Pharma"),
    Stock("Apollo Hospitals", "APOLLOHOSP.NS", "Pharma"),
    Stock("Max Healthcare", "MAXHEALTH.NS", "Pharma"),
    Stock("Biocon", "BIOCON.NS", "Pharma"),
    Stock("Mankind Pharma", "MANKIND.NS", "Pharma"),

    # ---------------- Auto ----------------
    Stock("Maruti Suzuki", "MARUTI.NS", "Auto"),
    Stock("Tata Motors", "TATAMOTORS.NS", "Auto"),
    Stock("Mahindra & Mahindra", "M&M.NS", "Auto", ("m&m", "mahindra")),
    Stock("Bajaj Auto", "BAJAJ-AUTO.NS", "Auto"),
    Stock("Hero MotoCorp", "HEROMOTOCO.NS", "Auto"),
    Stock("Eicher Motors", "EICHERMOT.NS", "Auto", ("royal enfield",)),
    Stock("TVS Motor", "TVSMOTOR.NS", "Auto"),
    Stock("Ashok Leyland", "ASHOKLEY.NS", "Auto"),
    Stock("Bosch", "BOSCHLTD.NS", "Auto"),
    Stock("MRF", "MRF.NS", "Auto"),

    # ---------------- Energy / Oil & Gas ----------------
    Stock("Reliance Industries", "RELIANCE.NS", "Energy", ("ril",)),
    Stock("Oil & Natural Gas Corp", "ONGC.NS", "Energy", ("ongc",)),
    Stock("Indian Oil Corporation", "IOC.NS", "Energy", ("iocl",)),
    Stock("Bharat Petroleum", "BPCL.NS", "Energy"),
    Stock("Hindustan Petroleum", "HINDPETRO.NS", "Energy", ("hpcl",)),
    Stock("GAIL India", "GAIL.NS", "Energy"),
    Stock("Adani Total Gas", "ATGL.NS", "Energy"),

    # ---------------- Metals & Mining ----------------
    Stock("Tata Steel", "TATASTEEL.NS", "Metals"),
    Stock("JSW Steel", "JSWSTEEL.NS", "Metals"),
    Stock("Hindalco Industries", "HINDALCO.NS", "Metals"),
    Stock("Vedanta", "VEDL.NS", "Metals"),
    Stock("Coal India", "COALINDIA.NS", "Metals"),
    Stock("NMDC", "NMDC.NS", "Metals"),
    Stock("SAIL", "SAIL.NS", "Metals"),
    Stock("Jindal Steel & Power", "JINDALSTEL.NS", "Metals"),

    # ---------------- Cement ----------------
    Stock("UltraTech Cement", "ULTRACEMCO.NS", "Cement"),
    Stock("Shree Cement", "SHREECEM.NS", "Cement"),
    Stock("Ambuja Cements", "AMBUJACEM.NS", "Cement"),
    Stock("ACC", "ACC.NS", "Cement"),
    Stock("Dalmia Bharat", "DALBHARAT.NS", "Cement"),

    # ---------------- Telecom ----------------
    Stock("Bharti Airtel", "BHARTIARTL.NS", "Telecom", ("airtel",)),
    Stock("Vodafone Idea", "IDEA.NS", "Telecom", ("vi",)),
    Stock("Indus Towers", "INDUSTOWER.NS", "Telecom"),

    # ---------------- Power / Utilities ----------------
    Stock("NTPC", "NTPC.NS", "Utilities"),
    Stock("Power Grid Corporation", "POWERGRID.NS", "Utilities"),
    Stock("Adani Power", "ADANIPOWER.NS", "Utilities"),
    Stock("Tata Power", "TATAPOWER.NS", "Utilities"),
    Stock("JSW Energy", "JSWENERGY.NS", "Utilities"),

    # ---------------- Consumer Durables / Retail ----------------
    Stock("Titan Company", "TITAN.NS", "Consumer"),
    Stock("Asian Paints", "ASIANPAINT.NS", "Consumer"),
    Stock("Berger Paints", "BERGEPAINT.NS", "Consumer"),
    Stock("Pidilite Industries", "PIDILITIND.NS", "Consumer"),
    Stock("DMart (Avenue Supermarts)", "DMART.NS", "Consumer", ("dmart", "avenue supermarts")),
    Stock("Trent", "TRENT.NS", "Consumer"),
    Stock("Page Industries", "PAGEIND.NS", "Consumer"),
    Stock("Bata India", "BATAINDIA.NS", "Consumer"),
    Stock("Voltas", "VOLTAS.NS", "Consumer"),
    Stock("Havells India", "HAVELLS.NS", "Consumer"),
    Stock("Whirlpool of India", "WHIRLPOOL.NS", "Consumer"),
    Stock("Crompton Greaves Consumer", "CROMPTON.NS", "Consumer"),

    # ---------------- Infra / Realty / Cap-goods ----------------
    Stock("Larsen & Toubro", "LT.NS", "Infrastructure", ("l&t",)),
    Stock("Adani Ports", "ADANIPORTS.NS", "Infrastructure"),
    Stock("Adani Enterprises", "ADANIENT.NS", "Infrastructure"),
    Stock("DLF", "DLF.NS", "Realty"),
    Stock("Godrej Properties", "GODREJPROP.NS", "Realty"),
    Stock("Oberoi Realty", "OBEROIRLTY.NS", "Realty"),
    Stock("Siemens India", "SIEMENS.NS", "Infrastructure"),
    Stock("ABB India", "ABB.NS", "Infrastructure"),
    Stock("Bharat Electronics", "BEL.NS", "Infrastructure"),
    Stock("Hindustan Aeronautics", "HAL.NS", "Infrastructure", ("hal",)),

    # ---------------- Chemicals ----------------
    Stock("UPL", "UPL.NS", "Chemicals"),
    Stock("PI Industries", "PIIND.NS", "Chemicals"),
    Stock("SRF", "SRF.NS", "Chemicals"),
    Stock("Tata Chemicals", "TATACHEM.NS", "Chemicals"),
]


def _norm(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


_BY_TICKER: Dict[str, Stock] = {s.ticker.upper(): s for s in UNIVERSE}
_BY_KEY: Dict[str, Stock] = {}
for _s in UNIVERSE:
    _BY_KEY[_norm(_s.name)] = _s
    _BY_KEY[_norm(_s.ticker.split(".")[0])] = _s
    for a in _s.aliases:
        _BY_KEY[_norm(a)] = _s


def resolve(query: str) -> Optional[Stock]:
    if not query:
        return None
    q = query.strip().upper()
    if q in _BY_TICKER:
        return _BY_TICKER[q]
    if q + ".NS" in _BY_TICKER:
        return _BY_TICKER[q + ".NS"]
    return _BY_KEY.get(_norm(query))


def all_tickers() -> List[str]:
    return [s.ticker for s in UNIVERSE]


def peers(sector: str, exclude: Optional[str] = None) -> List[Stock]:
    return [s for s in UNIVERSE if s.sector == sector and s.ticker != (exclude or "")]


def sectors() -> List[str]:
    return sorted({s.sector for s in UNIVERSE})


def search(prefix: str, limit: int = 10) -> List[Stock]:
    p = _norm(prefix)
    if not p:
        return []
    hits, seen = [], set()
    for s in UNIVERSE:
        keys = [_norm(s.name), _norm(s.ticker.split(".")[0])] + [_norm(a) for a in s.aliases]
        if any(k.startswith(p) or p in k for k in keys):
            if s.ticker not in seen:
                hits.append(s); seen.add(s.ticker)
        if len(hits) >= limit:
            break
    return hits
