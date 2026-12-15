"""Reconcile the general ledger to management financials."""

import pandas as pd


def reconcile_gl(gl_clean, mf):
    """Reconcile the general ledger to management financials."""
    gl_clean = gl_clean.copy()
    gl_clean["period"] = gl_clean["transaction_date"].dt.strftime("%Y-%m")

    # #
    # Monthly Totals Pivot Table
    gl_mf = gl_clean.pivot_table(index="period", columns="account_category", values="amount", aggfunc="sum")
    gl_mf["gross_profit"] = gl_mf["Revenue"] - gl_mf["COGS"]
    gl_mf["EBITDA"] = gl_mf["gross_profit"] - gl_mf["OpEx"]
    gl_mf = gl_mf[["Revenue", "COGS", "gross_profit", "OpEx", "EBITDA"]]
    gl_mf = gl_mf.rename(columns={"Revenue": "calculated_revenue",
                                  "COGS": "calculated_cogs",
                                  "gross_profit": "calculated_gross_profit",
                                  "OpEx": "calculated_opex",
                                  "EBITDA": "calculated_ebitda"
                                  })


    # Merge with reported monthly
    merged_summary = pd.merge(gl_mf, mf, on="period", how="inner")
    merged_summary = merged_summary.assign(
        rev_diff = round(merged_summary["calculated_revenue"] - merged_summary["reported_revenue"],2),
        cogs_diff = round(merged_summary["calculated_cogs"] - merged_summary["reported_cogs"],2),
        gp_diff = round(merged_summary["calculated_gross_profit"] - merged_summary["reported_gross_profit"],2),
        opex_diff = round(merged_summary["calculated_opex"] - merged_summary["reported_operating_expenses"],2),
        ebitda_diff = round(merged_summary["calculated_ebitda"] - merged_summary["reported_ebitda"],2)
    )

    merged_summary = merged_summary[["period",
                                     "calculated_revenue", "reported_revenue", "rev_diff",
                                     "calculated_cogs", "reported_cogs", "cogs_diff",
                                     "calculated_gross_profit", "reported_gross_profit", "gp_diff",
                                     "calculated_opex", "reported_operating_expenses", "opex_diff",
                                     "calculated_ebitda", "reported_ebitda", "ebitda_diff"]]

    # if > 5000, material
    material_diff = merged_summary[(abs(merged_summary["rev_diff"]) > 5000) |
                                   (abs(merged_summary["cogs_diff"]) > 5000) |
                                   (abs(merged_summary["gp_diff"]) > 5000) |
                                   (abs(merged_summary["opex_diff"]) > 5000) |
                                   (abs(merged_summary["ebitda_diff"]) > 5000)
    ]

    material_diff = material_diff.groupby("period").agg(
        rev_diff=("rev_diff", "sum"),
        cogs_diff=("cogs_diff", "sum"),
        gp_diff=("gp_diff", "sum"),
        opex_diff=("opex_diff", "sum"),
        ebitda_diff=("ebitda_diff", "sum")
    ).reset_index()

    print(material_diff)

    # Find material_diff in GL
    material_diff_gl = gl_clean[
        ((gl_clean["amount"].isin(material_diff["rev_diff"])) |
        (gl_clean["amount"]).isin(material_diff["cogs_diff"]) |
        (gl_clean["amount"]).isin(material_diff["opex_diff"])) &
        (gl_clean["period"]).isin(material_diff["period"])
    ]



    material_diff_gl = material_diff_gl.sort_values(by="period", ascending=True)

    print(material_diff_gl)

    return {
        "gl_clean": gl_clean,
        "gl_mf": gl_mf,
        "merged_summary": merged_summary,
        "material_diff": material_diff,
        "material_diff_gl": material_diff_gl,
    }
