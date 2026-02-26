"""
Anthropic Corporate Cash Flow Model
====================================
Models operating, investing, and financing cash flows based on
publicly available data, leaked ARR figures, and analyst estimates.

Usage:
    python cashflow_model.py              # Full report
    python cashflow_model.py --year 2024  # Single year
    python cashflow_model.py --chart      # Show matplotlib charts
"""

import argparse
import sys
from dataclasses import dataclass
from typing import Optional

try:
    import pandas as pd
    from tabulate import tabulate
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False

from data.funding_rounds import FUNDING_ROUNDS, TOTAL_RAISED_M
from data.financials import REVENUE_ESTIMATES, COST_ESTIMATES, REVENUE_MIX, UNIT_ECONOMICS


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class AnnualCashFlow:
    year: int

    # Operating Cash Flow (OCF)
    revenue_m: float
    cogs_m: float              # Compute/inference costs (COGS)
    gross_profit_m: float
    headcount_opex_m: float
    other_opex_m: float
    ebitda_m: float
    ocf_m: float               # Approximate OCF (EBITDA - working capital changes)

    # Investing Cash Flow (ICF)
    capex_m: float             # Infrastructure / GPU capex
    icf_m: float               # Negative = cash out

    # Financing Cash Flow (FinCF)
    equity_raised_m: float
    fincf_m: float

    # Net
    net_cash_change_m: float
    cumulative_cash_m: float

    # Derived
    burn_rate_monthly_m: float
    gross_margin_pct: float
    all_estimated: bool = True


# ---------------------------------------------------------------------------
# Builder
# ---------------------------------------------------------------------------

def build_cashflow_table() -> list[AnnualCashFlow]:
    """Construct annual cash flow rows from data sources."""

    # Index funding by year for easy lookup
    equity_by_year: dict[int, float] = {}
    for r in FUNDING_ROUNDS:
        yr = int(r["date"][:4])
        equity_by_year[yr] = equity_by_year.get(yr, 0) + r["amount_m"]

    rev_by_year = {r["year"]: r["revenue_m"] for r in REVENUE_ESTIMATES}
    cost_by_year = {c["year"]: c for c in COST_ESTIMATES}

    years = sorted(set(rev_by_year) | set(cost_by_year))

    rows: list[AnnualCashFlow] = []
    cumulative_cash = 0.0

    for year in years:
        rev = rev_by_year.get(year, 0.0)
        costs = cost_by_year.get(year, {})

        compute_m = costs.get("compute_m", 0.0)
        headcount_m = costs.get("headcount_m", 0.0)
        other_opex_m = costs.get("opex_other_m", 0.0)
        capex_m = costs.get("capex_m", 0.0)

        # P&L proxy
        gross_profit = rev - compute_m
        gross_margin = gross_profit / rev if rev > 0 else 0.0
        ebitda = gross_profit - headcount_m - other_opex_m

        # OCF: EBITDA is a reasonable proxy (no D&A detail available)
        ocf = ebitda

        # ICF: primarily capex outflows
        icf = -capex_m

        # FinCF: equity raised in this year
        equity_raised = equity_by_year.get(year, 0.0)
        fincf = equity_raised

        net_change = ocf + icf + fincf
        cumulative_cash += net_change

        burn_monthly = (-ocf / 12) if ocf < 0 else 0.0

        rows.append(AnnualCashFlow(
            year=year,
            revenue_m=rev,
            cogs_m=compute_m,
            gross_profit_m=gross_profit,
            headcount_opex_m=headcount_m,
            other_opex_m=other_opex_m,
            ebitda_m=ebitda,
            ocf_m=ocf,
            capex_m=capex_m,
            icf_m=icf,
            equity_raised_m=equity_raised,
            fincf_m=fincf,
            net_cash_change_m=net_change,
            cumulative_cash_m=cumulative_cash,
            burn_rate_monthly_m=burn_monthly,
            gross_margin_pct=gross_margin,
        ))

    return rows


# ---------------------------------------------------------------------------
# Runway Calculator
# ---------------------------------------------------------------------------

def compute_runway(rows: list[AnnualCashFlow]) -> dict:
    """Estimate runway from most recent cash position and burn rate."""
    latest = rows[-1]
    # Use cumulative cash as proxy for cash on hand
    cash_on_hand = max(latest.cumulative_cash_m, 0)
    monthly_burn = latest.burn_rate_monthly_m

    if monthly_burn <= 0:
        return {"status": "Cash flow positive", "runway_months": None, "cash_on_hand_m": cash_on_hand}

    runway_months = cash_on_hand / monthly_burn
    return {
        "status": "Burning cash",
        "runway_months": runway_months,
        "runway_years": runway_months / 12,
        "cash_on_hand_m": cash_on_hand,
        "monthly_burn_m": monthly_burn,
    }


# ---------------------------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------------------------

def fmt(val: float, prefix: str = "$", suffix: str = "M") -> str:
    sign = "-" if val < 0 else ""
    return f"{sign}{prefix}{abs(val):,.0f}{suffix}"


def pct(val: float) -> str:
    return f"{val*100:.1f}%"


def print_cashflow_table(rows: list[AnnualCashFlow], year: Optional[int] = None) -> None:
    if year:
        rows = [r for r in rows if r.year == year]
        if not rows:
            print(f"No data for year {year}")
            return

    headers = [
        "Year", "Revenue", "COGS\n(Compute)", "Gross\nProfit", "GM%",
        "Headcount\nOpEx", "Other\nOpEx", "EBITDA\n(OCF proxy)",
        "CapEx\n(ICF)", "Equity\nRaised", "Net Cash\nChange", "Cumul.\nCash",
    ]

    table = []
    for r in rows:
        table.append([
            r.year,
            fmt(r.revenue_m),
            fmt(r.cogs_m),
            fmt(r.gross_profit_m),
            pct(r.gross_margin_pct),
            fmt(r.headcount_opex_m),
            fmt(r.other_opex_m),
            fmt(r.ebitda_m),
            fmt(-r.capex_m),
            fmt(r.equity_raised_m),
            fmt(r.net_cash_change_m),
            fmt(r.cumulative_cash_m),
        ])

    print("\n" + "="*80)
    print("  ANTHROPIC CORPORATE CASH FLOW MODEL  (All figures ~estimated, USD millions)")
    print("="*80)
    print(tabulate(table, headers=headers, tablefmt="rounded_outline"))
    print("\n  * All figures are estimates from public sources. Anthropic is private.")
    print("  * COGS = cloud compute for training + inference.")
    print("  * OCF proxy = EBITDA (no D&A or working capital detail available).\n")


def print_segment_breakdown(rows: list[AnnualCashFlow]) -> None:
    print("="*80)
    print("  REVENUE SEGMENT MIX (estimated, most recent year)")
    print("="*80)
    latest = rows[-1]
    segments = [
        ["API Usage (pay-per-token)", pct(REVENUE_MIX["api_usage"]),
         fmt(latest.revenue_m * REVENUE_MIX["api_usage"])],
        ["Enterprise Contracts",      pct(REVENUE_MIX["enterprise"]),
         fmt(latest.revenue_m * REVENUE_MIX["enterprise"])],
        ["Subscriptions (Claude.ai)", pct(REVENUE_MIX["subscriptions"]),
         fmt(latest.revenue_m * REVENUE_MIX["subscriptions"])],
        ["Other (licensing, etc.)",   pct(REVENUE_MIX["other"]),
         fmt(latest.revenue_m * REVENUE_MIX["other"])],
    ]
    print(tabulate(segments, headers=["Segment", "% of Revenue", f"Est. {latest.year} Revenue"],
                   tablefmt="rounded_outline"))


def print_unit_economics() -> None:
    print("\n" + "="*80)
    print("  UNIT ECONOMICS (blended estimates)")
    print("="*80)
    ue = [
        ["Avg Revenue / 1M tokens",          f"${UNIT_ECONOMICS['avg_revenue_per_million_tokens']:.2f}"],
        ["Avg Compute Cost / 1M tokens",      f"${UNIT_ECONOMICS['avg_cost_per_million_tokens']:.2f}"],
        ["Token-level Gross Margin",          pct(1 - UNIT_ECONOMICS['avg_cost_per_million_tokens'] /
                                                      UNIT_ECONOMICS['avg_revenue_per_million_tokens'])],
        ["Est. Gross Margin (overall)",       pct(UNIT_ECONOMICS['gross_margin_pct'])],
        ["Frontier Model Training Cost",      fmt(UNIT_ECONOMICS['training_cost_per_major_model_m'])],
    ]
    print(tabulate(ue, headers=["Metric", "Value"], tablefmt="rounded_outline"))


def print_funding_summary() -> None:
    print("\n" + "="*80)
    print("  FINANCING CASH FLOWS — FUNDING ROUNDS")
    print("="*80)
    rows = []
    for r in FUNDING_ROUNDS:
        val_str = fmt(r["post_money_valuation_m"]) if r["post_money_valuation_m"] else "—"
        rows.append([r["date"][:7], r["round"], fmt(r["amount_m"]),
                     val_str, r["notes"]])
    print(tabulate(rows,
                   headers=["Date", "Round", "Amount", "Post-$ Valuation", "Notes"],
                   tablefmt="rounded_outline"))
    print(f"\n  Total capital raised: {fmt(TOTAL_RAISED_M)}\n")


def print_runway(rows: list[AnnualCashFlow]) -> None:
    print("="*80)
    print("  RUNWAY ANALYSIS")
    print("="*80)
    r = compute_runway(rows)
    if r["status"] == "Cash flow positive":
        print(f"  Status: {r['status']} (based on latest year EBITDA estimate)\n")
    else:
        print(f"  Status:             {r['status']}")
        print(f"  Est. Cash on Hand:  {fmt(r['cash_on_hand_m'])}")
        print(f"  Monthly Burn Rate:  {fmt(r['monthly_burn_m'])}/mo")
        print(f"  Est. Runway:        {r['runway_months']:.1f} months ({r['runway_years']:.1f} years)")
        print(f"\n  Note: Runway based on cumulative financing minus cumulative burn.")
        print(f"  Anthropic has significant committed capital from Amazon/Google not yet reflected.\n")


# ---------------------------------------------------------------------------
# Charting (optional)
# ---------------------------------------------------------------------------

def show_charts(rows: list[AnnualCashFlow]) -> None:
    try:
        import matplotlib.pyplot as plt
        import matplotlib.ticker as mticker
    except ImportError:
        print("matplotlib not installed. Run: pip install matplotlib")
        return

    years = [r.year for r in rows]
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("Anthropic Cash Flow Profile (Estimates)", fontsize=14, fontweight="bold")

    # 1. Revenue vs Total Costs
    ax = axes[0, 0]
    total_costs = [r.cogs_m + r.headcount_opex_m + r.other_opex_m for r in rows]
    ax.bar(years, [r.revenue_m for r in rows], label="Revenue", color="#2ecc71", alpha=0.85)
    ax.bar(years, total_costs, label="Total OpEx", color="#e74c3c", alpha=0.6)
    ax.set_title("Revenue vs. Operating Costs ($M)")
    ax.set_ylabel("USD Millions")
    ax.legend()
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}M"))

    # 2. EBITDA (OCF proxy)
    ax = axes[0, 1]
    colors = ["#e74c3c" if r.ebitda_m < 0 else "#2ecc71" for r in rows]
    ax.bar(years, [r.ebitda_m for r in rows], color=colors, alpha=0.85)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--")
    ax.set_title("EBITDA / OCF Proxy ($M)")
    ax.set_ylabel("USD Millions")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}M"))

    # 3. Cumulative Cash Position
    ax = axes[1, 0]
    ax.plot(years, [r.cumulative_cash_m for r in rows], marker="o", color="#3498db", linewidth=2.5)
    ax.fill_between(years, [r.cumulative_cash_m for r in rows], alpha=0.15, color="#3498db")
    ax.set_title("Cumulative Net Cash Position ($M)")
    ax.set_ylabel("USD Millions")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x:,.0f}M"))

    # 4. Gross Margin %
    ax = axes[1, 1]
    ax.plot(years, [r.gross_margin_pct * 100 for r in rows], marker="s", color="#9b59b6", linewidth=2.5)
    ax.set_title("Gross Margin % (Revenue - Compute Costs)")
    ax.set_ylabel("Gross Margin %")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.set_ylim(0, 100)

    plt.tight_layout()
    plt.savefig("anthropic_cashflow_charts.png", dpi=150, bbox_inches="tight")
    print("\n  Charts saved to: anthropic_cashflow_charts.png")
    plt.show()


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Anthropic Cash Flow Model")
    parser.add_argument("--year", type=int, help="Filter to a single year")
    parser.add_argument("--chart", action="store_true", help="Show matplotlib charts")
    parser.add_argument("--funding", action="store_true", help="Show funding rounds only")
    args = parser.parse_args()

    if not HAS_DEPS:
        print("Missing dependencies. Run:  pip install -r requirements.txt")
        sys.exit(1)

    rows = build_cashflow_table()

    if args.funding:
        print_funding_summary()
        return

    print_cashflow_table(rows, year=args.year)

    if not args.year:
        print_segment_breakdown(rows)
        print_unit_economics()
        print_funding_summary()
        print_runway(rows)

    if args.chart:
        show_charts(rows)


if __name__ == "__main__":
    main()
