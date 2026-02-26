"""
Anthropic funding rounds and capital structure data.
Sources: Crunchbase, public press releases, investor 10-K/10-Q disclosures.
All figures in USD millions. Estimates marked with ~.
"""

FUNDING_ROUNDS = [
    {
        "date": "2021-05-01",
        "round": "Series A",
        "amount_m": 124,
        "lead_investors": ["Spark Capital", "Google"],
        "post_money_valuation_m": None,
        "notes": "Seed/Series A from ex-OpenAI founders",
        "estimated": False,
    },
    {
        "date": "2022-04-01",
        "round": "Series B",
        "amount_m": 580,
        "lead_investors": ["Spark Capital", "Google"],
        "post_money_valuation_m": 4_100,
        "notes": "First large institutional round",
        "estimated": False,
    },
    {
        "date": "2023-02-01",
        "round": "Series C (Google)",
        "amount_m": 300,
        "lead_investors": ["Google"],
        "post_money_valuation_m": None,
        "notes": "Google strategic investment tranche 1",
        "estimated": False,
    },
    {
        "date": "2023-05-01",
        "round": "Series C Extension",
        "amount_m": 450,
        "lead_investors": ["Spark Capital", "Google"],
        "post_money_valuation_m": 4_600,
        "notes": "Series C close, multiple investors",
        "estimated": False,
    },
    {
        "date": "2023-09-01",
        "round": "Amazon Strategic (Tranche 1)",
        "amount_m": 1_250,
        "lead_investors": ["Amazon"],
        "post_money_valuation_m": None,
        "notes": "Amazon $4B commitment, first $1.25B tranche",
        "estimated": False,
    },
    {
        "date": "2024-03-01",
        "round": "Series D",
        "amount_m": 2_750,
        "lead_investors": ["Google", "Spark Capital"],
        "post_money_valuation_m": 18_000,
        "notes": "Series D including Google $2B commitment",
        "estimated": False,
    },
    {
        "date": "2024-11-01",
        "round": "Amazon Strategic (Tranche 2)",
        "amount_m": 2_750,
        "lead_investors": ["Amazon"],
        "post_money_valuation_m": None,
        "notes": "Remaining Amazon $4B commitment disbursed",
        "estimated": False,
    },
    {
        "date": "2025-03-01",
        "round": "Series E",
        "amount_m": 3_500,
        "lead_investors": ["Lightspeed", "Google", "Salesforce Ventures"],
        "post_money_valuation_m": 61_500,
        "notes": "Series E at $61.5B valuation",
        "estimated": False,
    },
]

# Cumulative capital raised through each period
TOTAL_RAISED_M = sum(r["amount_m"] for r in FUNDING_ROUNDS)
