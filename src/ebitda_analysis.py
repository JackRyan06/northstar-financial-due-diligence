"""Calculate annual and monthly EBITDA trends."""

import pandas as pd


def analyze_ebitda(merged_summary):
    """Calculate annual and monthly EBITDA trends."""
    monthly_ebitda = merged_summary.copy().sort_values('period')
    monthly_ebitda = monthly_ebitda.drop(columns=[ "reported_revenue",
                                                  "rev_diff", "calculated_cogs",
                                                  "reported_cogs", "cogs_diff",
                                                  "calculated_gross_profit", "reported_gross_profit",
                                                  "gp_diff", "calculated_opex",
                                                   "reported_operating_expenses", "opex_diff",
                                                   "reported_ebitda", "ebitda_diff"])

    monthly_ebitda["ebitda_margin"] = ((monthly_ebitda["calculated_ebitda"]/monthly_ebitda["calculated_revenue"]) * 100)
    monthly_ebitda = monthly_ebitda.rename(columns={"calculated_ebitda": "ebitda",
                                                    'calculated_revenue': "revenue",})
    monthly_ebitda["TTM"] = monthly_ebitda["ebitda"].rolling(window=12, min_periods=12).sum()
    monthly_ebitda["pct_change"] = (monthly_ebitda["ebitda"].pct_change()) * 100
    monthly_ebitda['ebitda_margin_change_pp'] = (monthly_ebitda['ebitda_margin'].diff())
    monthly_ebitda = monthly_ebitda[["period", 'revenue', "ebitda","pct_change","ebitda_margin", 'ebitda_margin_change_pp', "TTM"]]

    annual_ebitda = merged_summary.copy()
    annual_ebitda = annual_ebitda.drop(columns=[ "reported_revenue",
                                                  "rev_diff", "calculated_cogs",
                                                  "reported_cogs", "cogs_diff",
                                                  "calculated_gross_profit", "reported_gross_profit",
                                                  "gp_diff", "calculated_opex",
                                                   "reported_operating_expenses", "opex_diff",
                                                   "reported_ebitda", "ebitda_diff"])
    annual_ebitda["year"] = pd.to_datetime(annual_ebitda["period"]).dt.year
    annual_ebitda = annual_ebitda.drop(columns=["period"])
    annual_ebitda = annual_ebitda.groupby("year").agg(
        revenue=("calculated_revenue", "sum"),
        ebitda=("calculated_ebitda", "sum"),
    )
    annual_ebitda = annual_ebitda.assign(
        pct_change=annual_ebitda["ebitda"].pct_change() * 100,
        ebitda_margin=(annual_ebitda["ebitda"]/annual_ebitda["revenue"]) * 100,
    )
    annual_ebitda["ebitda_margin_change_pp"] = (
        annual_ebitda["ebitda_margin"].diff()
    )


    print("EBITDA Trends:  \n"
          "Annual Trends: \n"
          f"{annual_ebitda}\n"
          "Monthly Trends: \n"
          f"{monthly_ebitda}\n"
          f"Best and Worst Months: \n"
          "Best:  \n"
          f"{monthly_ebitda.sort_values(by="ebitda", ascending=False).head(3)}\n"
          "Worst:  \n"
          f"{monthly_ebitda.sort_values(by="ebitda", ascending=True).head(3)}\n"
    )

    return {
        "monthly_ebitda": monthly_ebitda,
        "annual_ebitda": annual_ebitda,
    }
