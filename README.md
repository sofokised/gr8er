# gr8er — Anthropic Cash Flow Analysis

A structured model for analyzing Anthropic's corporate cash flow profile using
publicly available data, leaked ARR figures, and analyst estimates.

> **Anthropic is a private company.** All figures are estimates derived from
> public sources (press releases, Crunchbase, investor 10-K disclosures, The
> Information, Bloomberg). Treat every number as an approximation.

---

## What's Modeled

| Category | What's Tracked |
|---|---|
| **Operating CF** | Revenue, compute COGS, headcount, other OpEx → EBITDA/OCF proxy |
| **Investing CF** | Infrastructure CapEx (GPU/TPU buildout) |
| **Financing CF** | Equity rounds (Amazon, Google, Series A–E) |
| **Unit Economics** | Revenue/cost per million tokens, gross margin |
| **Runway** | Cumulative cash position vs. monthly burn |

---

## Quickstart

```bash
pip install -r requirements.txt

# Full report (all years)
python cashflow_model.py

# Single year deep-dive
python cashflow_model.py --year 2024

# With matplotlib charts (saved to PNG)
python cashflow_model.py --chart

# Funding rounds only
python cashflow_model.py --funding

# Export to CSV spreadsheets
python export_spreadsheet.py

# Export to a specific directory
python export_spreadsheet.py --output-dir ./output
```

---

## Output Files (CSV)

| File | Contents |
|---|---|
| `cashflow_statement.csv` | Full three-section cash flow by year |
| `funding_rounds.csv` | All financing rounds with valuations |
| `revenue_segments.csv` | Revenue mix by segment + historical ARR |
| `unit_economics.csv` | Token-level margins and training costs |

---

## Project Structure

```
gr8er/
├── cashflow_model.py       # Core model, analysis engine, CLI
├── export_spreadsheet.py   # CSV/spreadsheet exporter
├── requirements.txt
└── data/
    ├── funding_rounds.py   # Funding history (dates, amounts, investors)
    └── financials.py       # Revenue, cost, and unit economics estimates
```

---

## Data Sources

- **Funding**: Crunchbase, public press releases, Amazon/Google 10-K filings
- **Revenue**: The Information (leaked ARR), Bloomberg, analyst estimates
- **Costs**: Analyst models, disclosed headcount × industry salary benchmarks,
  public cloud pricing for GPU/TPU compute
- **Unit Economics**: Anthropic's published API pricing, inferred inference costs