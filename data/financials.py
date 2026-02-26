"""
Anthropic estimated financial data by year.
Sources: The Information, Bloomberg, WSJ, leaked ARR figures, analyst estimates.
All figures in USD millions. Estimates marked with estimated=True.
"""

# Annual Revenue Estimates (ARR snapshots converted to annual)
REVENUE_ESTIMATES = [
    {"year": 2022, "revenue_m": 5,   "estimated": True,  "source": "Analyst estimate, pre-commercial launch"},
    {"year": 2023, "revenue_m": 100,  "estimated": True,  "source": "The Information, leaked ARR ~$100M mid-2023"},
    {"year": 2024, "revenue_m": 875,  "estimated": True,  "source": "Bloomberg estimate; $1B ARR reported late 2024"},
    {"year": 2025, "revenue_m": 3_000,"estimated": True,  "source": "Analyst consensus range $2.5B-$4B"},
    {"year": 2026, "revenue_m": 8_000,"estimated": True,  "source": "Projected; assumes continued hypergrowth"},
]

# Annual Operating Cost Estimates
# Key cost drivers: compute (training + inference), headcount, offices
COST_ESTIMATES = [
    {
        "year": 2022,
        "compute_m": 200,        # Training large models
        "headcount_m": 50,       # ~150 employees @ ~$330K fully-loaded
        "opex_other_m": 20,
        "capex_m": 50,
        "estimated": True,
    },
    {
        "year": 2023,
        "compute_m": 800,        # Claude 1 + Claude 2 training + inference scaling
        "headcount_m": 200,      # ~600 employees
        "opex_other_m": 75,
        "capex_m": 150,
        "estimated": True,
    },
    {
        "year": 2024,
        "compute_m": 2_500,      # Claude 3 family training; inference at scale
        "headcount_m": 500,      # ~1500+ employees
        "opex_other_m": 200,
        "capex_m": 400,
        "estimated": True,
    },
    {
        "year": 2025,
        "compute_m": 5_000,      # Claude 3.5/4 training; massive inference
        "headcount_m": 900,      # ~2500+ employees
        "opex_other_m": 350,
        "capex_m": 700,
        "estimated": True,
    },
    {
        "year": 2026,
        "compute_m": 9_000,      # Next-gen model training cycle
        "headcount_m": 1_500,
        "opex_other_m": 500,
        "capex_m": 1_000,
        "estimated": True,
    },
]

# Revenue breakdown by segment (% of total, estimated)
REVENUE_MIX = {
    "api_usage": 0.55,        # Pay-per-token API (developers, enterprises)
    "enterprise": 0.30,       # Claude for Work / enterprise contracts
    "subscriptions": 0.10,    # Claude.ai Pro/Team subscriptions
    "other": 0.05,            # Partnerships, licensing
}

# Unit economics estimates
UNIT_ECONOMICS = {
    "avg_revenue_per_million_tokens": 8.0,   # blended across models (USD)
    "avg_cost_per_million_tokens": 4.5,      # inference compute cost (USD)
    "gross_margin_pct": 0.44,               # estimated gross margin
    "training_cost_per_major_model_m": 500,  # frontier model training run
}
