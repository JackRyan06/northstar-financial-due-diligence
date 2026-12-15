"""Classify proposed add-backs and calculate adjusted EBITDA."""

import pandas as pd


def calculate_adjusted_ebitda(adj_clean, merged_summary):
    """Classify proposed add-backs and calculate adjusted EBITDA."""
    adj_clean = adj_clean.copy()
    adj_clean["analyst_classification"] = "Needs Review"
    adj_clean.loc[(adj_clean["recurrence_indicator"] == "Non-recurring") &
                  (adj_clean["category"] != "Travel & Entertainment"),
                        "analyst_classification"] = "Accepted"
    adj_clean.loc[adj_clean["recurrence_indicator"] == "Recurring", "analyst_classification"] = "Rejected"

    adj_clean["year"] = pd.to_datetime(adj_clean["date"]).dt.year
    adj_clean = adj_clean.drop(columns=["date"])

    adjustments_pt = adj_clean.copy().pivot_table(index="year",columns="analyst_classification",values="amount",aggfunc="sum").fillna(0)
    adjustments_pt = adjustments_pt.reindex(
        columns=['Accepted', 'Needs Review', 'Rejected'], fill_value=0
    )

    reported_ebitda_yr = merged_summary.copy()
    reported_ebitda_yr["year"] = pd.to_datetime(reported_ebitda_yr["period"]).dt.year
    reported_ebitda_yr = reported_ebitda_yr.groupby("year").agg(
        reported_ebitda=("reported_ebitda", "sum"),
        calculated_ebitda=("calculated_ebitda", "sum"),
        revenue=("calculated_revenue", "sum")
    )
    reported_ebitda_yr["ebitda_diff"] = (
            reported_ebitda_yr["calculated_ebitda"] -
            reported_ebitda_yr["reported_ebitda"]
    )

    adjusted_ebitda = pd.merge(
        reported_ebitda_yr,
        adjustments_pt,
        on="year",
        how="left",
        validate="one_to_one"
    )

    adjusted_ebitda[["Accepted", "Needs Review", "Rejected"]] = (
        adjusted_ebitda[["Accepted", "Needs Review", "Rejected"]]
        .fillna(0)
    )
    adjusted_ebitda["accepted_adjustments"] = (adjusted_ebitda["Accepted"])

    adjusted_ebitda["adjusted_ebitda"] = adjusted_ebitda["accepted_adjustments"] + adjusted_ebitda["reported_ebitda"]

    adjusted_ebitda = adjusted_ebitda.drop(columns="Accepted")

    adjusted_ebitda["reported_ebitda_margin"] = (
            adjusted_ebitda["reported_ebitda"] /
            adjusted_ebitda["revenue"] * 100
    )

    adjusted_ebitda["adjusted_ebitda_margin"] = (
            adjusted_ebitda["adjusted_ebitda"] /
            adjusted_ebitda["revenue"] * 100
    )

    adjusted_ebitda["ebitda_uplift_pct"] = (
            adjusted_ebitda["accepted_adjustments"] /
            adjusted_ebitda["reported_ebitda"] * 100
    )

    adjusted_ebitda["margin_uplift_pp"] = (
            adjusted_ebitda["adjusted_ebitda_margin"] -
            adjusted_ebitda["reported_ebitda_margin"]
    )


    print("QoE Adjustments: \n"
          "Year-by-Year: \n"
          f"{adjustments_pt}\n"
          "\n"
          "Adjusted EBITDA: \n"
          f"{adjusted_ebitda}\n"
          )


    return {
        "adj_clean": adj_clean,
        "adjustments_pt": adjustments_pt,
        "reported_ebitda_yr": reported_ebitda_yr,
        "adjusted_ebitda": adjusted_ebitda,
    }
