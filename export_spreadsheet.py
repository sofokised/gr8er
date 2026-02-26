"""
Export Anthropic Cash Flow Model to structured CSV spreadsheets.

Generates four CSV files:
  1. cashflow_statement.csv      — Three-statement cash flow by year
  2. funding_rounds.csv          — Financing history
  3. revenue_segments.csv        — Revenue mix breakdown
  4. unit_economics.csv          — Token-level and margin metrics

Usage:
    python export_spreadsheet.py
    python export_spreadsheet.py --output-dir ./output
"""

import argparse
import csv
import os
from cashflow_model import build_cashflow_table, compute_runway
from data.funding_rounds import FUNDING_ROUNDS, TOTAL_RAISED_M
from data.financials import REVENUE_ESTIMATES, REVENUE_MIX, UNIT_ECONOMICS


def export_cashflow_statement(rows, output_dir: str) -> str:
    path = os.path.join(output_dir, "cashflow_statement.csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)

        # Header block
        writer.writerow(["ANTHROPIC CORPORATE CASH FLOW MODEL"])
        writer.writerow(["All figures in USD Millions (estimated from public sources)"])
        writer.writerow(["Anthropic is a private company; all figures are estimates"])
        writer.writerow([])

        # Column headers
        writer.writerow([
            "Year",
            # Operating
            "Revenue ($M)", "COGS - Compute ($M)", "Gross Profit ($M)", "Gross Margin %",
            "Headcount & Payroll ($M)", "Other OpEx ($M)", "Total OpEx ($M)",
            "EBITDA ($M)", "OCF Proxy ($M)",
            # Investing
            "CapEx - Infrastructure ($M)", "Investing CF ($M)",
            # Financing
            "Equity Raised ($M)", "Financing CF ($M)",
            # Net
            "Net Cash Change ($M)", "Cumulative Cash ($M)",
            # KPIs
            "Monthly Burn Rate ($M)", "All Estimated?",
        ])

        for r in rows:
            total_opex = r.headcount_opex_m + r.other_opex_m
            writer.writerow([
                r.year,
                r.revenue_m, r.cogs_m, r.gross_profit_m,
                f"{r.gross_margin_pct*100:.1f}%",
                r.headcount_opex_m, r.other_opex_m, total_opex,
                r.ebitda_m, r.ocf_m,
                -r.capex_m, r.icf_m,
                r.equity_raised_m, r.fincf_m,
                r.net_cash_change_m, r.cumulative_cash_m,
                round(r.burn_rate_monthly_m, 1),
                "Yes" if r.all_estimated else "Partial",
            ])

        # Runway summary
        writer.writerow([])
        writer.writerow(["RUNWAY ANALYSIS"])
        runway = compute_runway(rows)
        for k, v in runway.items():
            writer.writerow([k, v])

    return path


def export_funding_rounds(output_dir: str) -> str:
    path = os.path.join(output_dir, "funding_rounds.csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ANTHROPIC FUNDING ROUNDS — FINANCING CASH FLOWS"])
        writer.writerow(["Source: Public press releases, Crunchbase, investor 10-K disclosures"])
        writer.writerow([])
        writer.writerow(["Date", "Round", "Amount ($M)", "Post-Money Valuation ($M)",
                         "Lead Investors", "Notes", "Estimated"])
        for r in FUNDING_ROUNDS:
            writer.writerow([
                r["date"],
                r["round"],
                r["amount_m"],
                r["post_money_valuation_m"] if r["post_money_valuation_m"] else "N/A",
                ", ".join(r["lead_investors"]),
                r["notes"],
                "No" if not r["estimated"] else "Yes",
            ])
        writer.writerow([])
        writer.writerow(["Total Raised ($M)", TOTAL_RAISED_M])
    return path


def export_revenue_segments(rows, output_dir: str) -> str:
    path = os.path.join(output_dir, "revenue_segments.csv")
    latest = rows[-1]
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ANTHROPIC REVENUE SEGMENT BREAKDOWN"])
        writer.writerow(["Estimates; mix assumed stable across recent years"])
        writer.writerow([])
        writer.writerow(["Segment", "% of Revenue", f"Est. {latest.year} Revenue ($M)"])
        for seg, pct in REVENUE_MIX.items():
            seg_label = seg.replace("_", " ").title()
            writer.writerow([seg_label, f"{pct*100:.0f}%", round(latest.revenue_m * pct, 0)])
        writer.writerow([])
        writer.writerow(["Historical Revenue Estimates"])
        writer.writerow(["Year", "Revenue ($M)", "Source", "Estimated?"])
        for r in REVENUE_ESTIMATES:
            writer.writerow([r["year"], r["revenue_m"], r["source"], "Yes" if r["estimated"] else "No"])
    return path


def export_unit_economics(output_dir: str) -> str:
    path = os.path.join(output_dir, "unit_economics.csv")
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["ANTHROPIC UNIT ECONOMICS"])
        writer.writerow(["Blended estimates across model tiers"])
        writer.writerow([])
        writer.writerow(["Metric", "Value", "Unit", "Notes"])
        writer.writerow([
            "Avg Revenue per 1M tokens",
            UNIT_ECONOMICS["avg_revenue_per_million_tokens"],
            "USD",
            "Blended across Haiku/Sonnet/Opus pricing tiers",
        ])
        writer.writerow([
            "Avg Compute Cost per 1M tokens",
            UNIT_ECONOMICS["avg_cost_per_million_tokens"],
            "USD",
            "Inference compute cost on cloud TPU/GPU",
        ])
        token_margin = (1 - UNIT_ECONOMICS["avg_cost_per_million_tokens"] /
                            UNIT_ECONOMICS["avg_revenue_per_million_tokens"])
        writer.writerow([
            "Token-level Gross Margin",
            f"{token_margin*100:.1f}%",
            "%",
            "Revenue minus inference compute only",
        ])
        writer.writerow([
            "Overall Gross Margin",
            f"{UNIT_ECONOMICS['gross_margin_pct']*100:.1f}%",
            "%",
            "Includes some training cost amortization",
        ])
        writer.writerow([
            "Frontier Model Training Cost",
            UNIT_ECONOMICS["training_cost_per_major_model_m"],
            "USD M",
            "Estimated per major model release (Claude 3 / 4 scale)",
        ])
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Anthropic Cash Flow Model to CSV")
    parser.add_argument("--output-dir", default=".", help="Directory to write CSV files")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    rows = build_cashflow_table()

    files = [
        export_cashflow_statement(rows, args.output_dir),
        export_funding_rounds(args.output_dir),
        export_revenue_segments(rows, args.output_dir),
        export_unit_economics(args.output_dir),
    ]

    print("\nExported CSV files:")
    for f in files:
        print(f"  {f}")
    print("\nOpen in Excel, Google Sheets, or Numbers for full spreadsheet view.\n")


if __name__ == "__main__":
    main()
