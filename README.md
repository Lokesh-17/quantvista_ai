# QuantVista AI

**AI-assisted Indian equity research platform** — a multi-factor screener, valuation lab, and
decision-support dashboard that feels like a mini Bloomberg Terminal with an embedded
analyst sidekick.

> **Not** a stock-prediction oracle. Every output is framed as a **model-confidence** signal.

---

## 1. What it does

Type a name or ticker (`TCS`, `Zomato`, `RELIANCE`, `ITC.NS`, …). The platform:

1. Resolves the query against a curated universe of 110+ Indian listings.
2. Pulls live fundamentals, statements, and price history via **yfinance**.
3. Classifies the sector and applies a sector-aware profile of weights and assumptions.
4. Computes growth, margin, return, leverage, cash-flow and stability metrics.
5. Runs a two-stage **simplified DCF** plus relative-multiples comparison.
6. Scores the stock across five factors — Value, Growth, Quality, Risk, Momentum.
7. Aggregates into a composite verdict (Likely Undervalued → Likely Overvalued).
8. Issues a recommendation (Strong Buy / Buy / Hold / Avoid) gated by **confidence**.
9. Renders a rule-based, deterministic AI narrative explaining the call.
10. Shows interactive Plotly charts, factor radar, peer comparison, and key cards.

---

## 2. Quick start

```bash
cd quantvista_ai
python -m venv .venv && source .venv/bin/activate     # optional
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

No API keys required. `.env.example` lists optional integrations (Alpha Vantage, Anthropic) for future use.

---

## 3. Project structure

```
quantvista_ai/
├── app.py                       # Streamlit dashboard (entry point)
├── backend/
│   ├── universe.py              # Curated 110+ Indian stocks (ticker, sector, aliases)
│   ├── sector_classifier.py     # Canonical sector + sector profile weights
│   ├── data_fetch.py            # yfinance wrapper, normalizes statements
│   ├── financial_analysis.py    # Ratios, growth, margins, ROE/ROCE, cash flow, stability
│   ├── valuation.py             # Two-stage DCF + relative multiples + peer table
│   ├── scoring.py               # Five-factor scoring + composite + confidence engine
│   ├── recommendation.py        # Strong Buy / Buy / Hold / Avoid + confidence gating
│   ├── ai_explainer.py          # Rule-based natural-language narrative
│   └── engine.py                # Orchestrator — analyze(query) -> bundle
├── frontend/                    # Next.js + Tailwind scaffold (optional upgrade)
├── assets/                      # Static assets
├── data/                        # Cache / scratch
├── .streamlit/config.toml       # Dark theme
├── .env.example
└── requirements.txt
```

---

## 4. System architecture

```
        ┌───────────────────────────────────────────────┐
        │              Streamlit / Next.js              │
        │  (search bar · cards · charts · radar · peers)│
        └──────────────────────┬────────────────────────┘
                               │ engine.analyze(query)
                               ▼
        ┌───────────────────────────────────────────────┐
        │                  ORCHESTRATOR                 │
        │              backend/engine.py                │
        └──────────────────────┬────────────────────────┘
                               ▼
   ┌──────────┐    ┌──────────────────┐    ┌──────────────┐
   │universe  │    │ data_fetch       │    │ sector_       │
   │.resolve  │───▶│ (yfinance)       │───▶│ classifier    │
   └──────────┘    └─────────┬────────┘    └──────────────┘
                             ▼
                  ┌───────────────────────┐
                  │ financial_analysis    │ (ratios, growth, stability)
                  └──────────┬────────────┘
                             ▼
        ┌──────────────────────────────────────┐
        │ valuation (DCF) │ valuation (rel)    │
        └────────────────┬─────────────────────┘
                         ▼
                ┌──────────────────┐
                │ scoring (5 sub-  │
                │ scores + conf.)  │
                └────────┬─────────┘
                         ▼
                ┌──────────────────┐
                │ recommendation   │ (gated by confidence + risk)
                └────────┬─────────┘
                         ▼
                ┌──────────────────┐
                │ ai_explainer     │ (deterministic prose)
                └──────────────────┘
```

---

## 5. Data flow

1. **Resolve.** `universe.resolve(query)` maps `"Zomato"`, `"zomato"`, `"ZOMATO"`, `"ZOMATO.NS"` to the same `Stock` entry.
2. **Fetch.** `data_fetch.bundle(query)` pulls overview/info, 5-year price history, and three financial statements via yfinance. Missing fields are coerced to `None` instead of raising.
3. **Classify.** `sector_classifier.classify(...)` prefers the curated sector, falling back to Yahoo's `sector`/`industry` string via a coarse keyword map.
4. **Analyse.** `financial_analysis.analyze(...)` computes ~25 derived metrics — every one tolerant of missing inputs.
5. **Value.** `valuation.simple_dcf(...)` and `valuation.relative_multiples(...)` produce intrinsic-per-share and a `cheap/fair/rich` signal per multiple.
6. **Score.** `scoring.compute(...)` outputs five sub-scores in `[0, 100]`, blends them with sector-aware weights, and computes a confidence band.
7. **Recommend.** `recommendation.generate(...)` maps composite + confidence + risk into one of four labels.
8. **Explain.** `ai_explainer.explain(...)` produces a headline, full narrative, and disclaimer.
9. **Render.** The Streamlit UI (or Next.js scaffold) consumes a single bundle dict.

---

## 6. Scoring methodology

Each sub-score is rescaled linearly into `[0, 100]`:

| Factor   | Inputs                                                              |
|----------|---------------------------------------------------------------------|
| Value    | P/E vs sector typical, EV/EBITDA vs sector typical, P/B, P/S, DCF upside |
| Growth   | Revenue YoY, Revenue 3y CAGR, Earnings YoY, Earnings 3y CAGR, EBITDA YoY |
| Quality  | ROE, ROCE, Operating margin, Net margin, FCF margin, CFO/NI         |
| Risk     | Debt/Equity, Net debt / EBITDA, Current ratio, Earnings volatility, Revenue volatility, Beta — *all inverted* |
| Momentum | 6-month and 12-month total return                                   |

Composite = weighted average using **base weights** (`Value 0.25 · Growth 0.25 · Quality 0.25 · Risk 0.15 · Momentum 0.10`), multiplied by **sector profile multipliers**, then renormalized over sub-scores that actually have data.

Verdict bands (composite):
- `≥ 70` → Likely Undervalued
- `55–69` → Modestly Undervalued
- `45–54` → Fairly Valued
- `30–44` → Modestly Overvalued
- `< 30` → Likely Overvalued

---

## 7. Confidence methodology

We never call this "accuracy." Confidence is an internal signal about **how much to trust this score**, built from three components:

| Component       | What it measures                                                 |
|-----------------|------------------------------------------------------------------|
| Agreement (45%) | Low dispersion across the five sub-scores → factors agree on direction. |
| Completeness (30%) | How many key fundamental fields were available.                |
| Coverage (25%)  | How many sub-scores out of five we were able to compute.         |

The blended raw value is squashed into the **[35%, 92%] band** so the system never claims fake hedge-fund-grade certainty.

Confidence gating rules:
- If confidence `< 55%`, a "Strong Buy" is demoted to "Buy" and a "Buy" to "Hold."
- If the risk sub-score `< 25`, the recommendation is capped at "Hold."

---

## 8. DCF assumptions

A transparent two-stage model — *educational, not a forecast*.

- **Base FCF** = latest free cash flow from the cash-flow statement (or yfinance fallback).
- **Stage 1**: explicit projection at `fcf_growth_high` for 5 years, where `high_growth = clamp(0.5·rev_3y_cagr + 0.5·earnings_3y_cagr, 2%, 25%)`.
- **Stage 2**: Gordon growth terminal value at 4–4.5% (sector-dependent).
- **Discount rate**: sector-aware WACC proxy (10% – 13.5%).
- **Equity value** = Enterprise value − Net debt.
- **Intrinsic per share** = Equity value ÷ Shares outstanding.

When base FCF is missing or non-positive, the DCF is skipped entirely and relative valuation drives the value sub-score.

---

## 9. Real-world limitations

- **Data quality.** yfinance is community-maintained and occasionally inaccurate for Indian listings (especially smaller caps). Cross-check against the BSE/NSE filings before acting on anything.
- **Trailing only.** The model is historical; it cannot see management guidance, demand-side shocks, or competitive dynamics.
- **Sector profiles are coarse.** A bank and an NBFC share the "Financials" bucket here. For production use, refine via GICS / NIC codes.
- **DCF is illustrative.** A real DCF needs explicit revenue, margin, capex, working-capital and tax models per year. Ours is intentionally simple.
- **No fundamental forecasts.** No consensus estimates are integrated. The growth sub-score reflects backward-looking growth only.
- **Survivorship & event risk.** Mergers, splits, and large one-off items can distort YoY changes.
- **Currency.** All metrics assume INR. Cross-listed names (e.g. ADRs) are not handled.
- **No advice.** This is decision support. Always combine with qualitative diligence.

---

## 10. Interview preparation

### How to pitch the project (60–90 seconds)

> "I built **QuantVista AI**, a Python + Streamlit equity research platform focused on the Indian market. It pulls fundamentals via yfinance, classifies stocks into sector buckets with sector-specific weighting, then scores them across five factors — Value, Growth, Quality, Risk and Momentum. A simplified two-stage DCF and a peer-relative multiples view feed the Value sub-score. The composite is gated by a **confidence signal** that combines factor agreement, data completeness and coverage. Crucially, I framed everything as decision support: I never call the output accuracy, only model-confidence, and the band is clamped to [35%, 92%] so the platform doesn't claim certainty it can't have. The code is fully modular — `backend/engine.py` is the single orchestrator — and the same payload powers a Next.js scaffold for future upgrade."

### 10 likely interview questions + strong answers

**Q1. How is your composite score different from a single-factor screen like P/E?**
A composite blends *value* with *growth*, *quality*, *risk* and *momentum* so a low-P/E **trap** (cheap because the business is melting) doesn't pass the screen. The other four factors penalize it. P/E alone has no view on ROE, leverage or cash conversion.

**Q2. Walk me through your DCF assumptions.**
Two-stage. Stage-1 growth is derived from a *clamped* blend of revenue and earnings 3-year CAGRs — clamped between 2% and 25% so one hot year doesn't blow up the model. Stage 2 is Gordon growth at 4–4.5% (long-run nominal India GDP-like). Discount rate is sector-aware between 10% and 13.5%. Net debt is subtracted to get equity value, divided by shares to get intrinsic per share.

**Q3. Why bound confidence to [35%, 92%]?**
Because (a) a model that uses only public fundamentals and simplified valuation can't honestly claim 99% confidence, and (b) a model that runs at all almost never has *no* signal. Squashing into a realistic band is a deliberate UX choice: it makes the tool useful without making it misleading.

**Q4. How would you handle a stock that just had a one-off gain or loss?**
The volatility sub-component already penalizes lumpy earnings. I'd add a normalization layer that strips one-off items (yfinance exposes them under `Total Unusual Items`) before computing margins and growth. That's on the roadmap.

**Q5. Banks and IT firms can't be scored the same way. How does the platform handle that?**
Each sector has a `SectorProfile` with **factor multipliers** (e.g. banks down-weight Value because absolute P/E means little there and up-weight Quality), plus a `debt_is_structural` flag that disables the leverage penalty for banks and NBFCs.

**Q6. Where would this fall over in production?**
Three places. (1) yfinance is unreliable for the long tail of mid/small caps — I'd switch to a paid provider like Refinitiv or Tijori. (2) The DCF is far too simple for true intrinsic valuation; I'd build per-line forecasting. (3) No consensus estimates — adding broker estimates dramatically improves the Growth signal.

**Q7. How do you avoid look-ahead bias?**
At inference time none — we use the latest reported figures, not future ones. For a backtest, every metric must use only the data that was *publicly available on the as-of date* (point-in-time fundamentals). yfinance does not natively provide PIT data; for a real backtest you'd need a vendor like Compustat PIT.

**Q8. Why rule-based explanations instead of an LLM?**
Determinism, latency, no API cost, no hallucination risk. The explanations are templated on the same numbers the user sees in the cards — they cannot drift. The architecture leaves room to call Claude as an optional "polish" pass; that's a one-line swap in `ai_explainer.explain()`.

**Q9. What's your stance on the "Strong Buy" label given the disclaimer?**
The label is a decision-support shortcut, not a promise. Two guardrails keep it honest: (1) confidence-gating demotes Strong Buy/Buy when confidence < 55%; (2) the risk sub-score can cap the call at Hold regardless of composite. The UI shows the band and the confidence so a user can see the *whole* picture, not just the label.

**Q10. How would you scale this to 5,000 names with daily refresh?**
Replace the synchronous yfinance calls with an async pull into a Parquet/DuckDB store on a nightly cron. Pre-compute the analysis bundle per ticker and serve it from a FastAPI endpoint behind Redis. Re-run scoring only when a statement is restated or a new quarter is published. The Streamlit/Next.js UI becomes a thin read layer.

---

## 11. Roadmap

- Replace `lru_cache` with persistent Parquet cache (`data/cache/`)
- One-off-item normalization pass
- Consensus-estimate integration (Refinitiv / Bloomberg)
- Per-line forecast-driven DCF
- Optional LLM polish in `ai_explainer.polish_with_claude(...)`
- Walk-forward backtest harness for the scoring system
- Mobile-friendly Next.js production build

---

## License

Internal/portfolio prototype. No warranty. Not investment advice.
