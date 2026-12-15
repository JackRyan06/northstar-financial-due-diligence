
"""Analyze add-back amounts, acceptance, and mix."""


def analyze_adjustment_quality(adj_clean, adjusted_ebitda):
    """Analyze add-back amounts, acceptance, and mix."""

    adj_qual = adj_clean.copy()

    # Adjustment classification indicators
    adj_qual["accepted"] = 0
    adj_qual["rejected"] = 0
    adj_qual["needs_review"] = 0

    adj_qual.loc[
        adj_qual["analyst_classification"] == "Accepted",
        "accepted"
    ] = 1

    adj_qual.loc[
        adj_qual["analyst_classification"] == "Rejected",
        "rejected"
    ] = 1

    adj_qual.loc[
        adj_qual["analyst_classification"] == "Needs Review",
        "needs_review"
    ] = 1

    # Recurring expense analysis
    recurring_adjustments = adj_qual.loc[
        adj_qual["recurrence_indicator"].str.strip().str.lower() == "recurring"
    ].groupby("description").agg(
        count=("adjustment_id", "count"),
        amount=("amount", "sum"),
        years_present=("year", "nunique")
    ).sort_values("amount", ascending=False)

    # Annual proposed adjustments
    yearly_prop_addback = adj_qual.groupby("year").agg(
        proposed_adjustment=("amount", "sum"),
        num_accepted=("accepted", "sum"),
        num_rejected=("rejected", "sum"),
        num_needs_review=("needs_review", "sum"),
        total_adjustments=("adjustment_id", "count")
    )

    # Preserve all financial reporting years
    yearly_prop_addback = yearly_prop_addback.reindex(
        adjusted_ebitda.index,
        fill_value=0
    ).sort_index()

    # Annual adjustment diagnostics
    adjustment_diagnostics = yearly_prop_addback.assign(
        pct_of_reported_ebitda=(
            yearly_prop_addback["proposed_adjustment"] /
            adjusted_ebitda["reported_ebitda"].replace(0, float("nan"))
        ) * 100,

        acceptance_rate_count=(
            yearly_prop_addback["num_accepted"] /
            yearly_prop_addback["total_adjustments"].replace(0, float("nan"))
        ) * 100
    )

    adjustment_diagnostics = adjustment_diagnostics[[
        "proposed_adjustment",
        "pct_of_reported_ebitda",
        "num_accepted",
        "num_rejected",
        "num_needs_review",
        "total_adjustments",
        "acceptance_rate_count"
    ]].copy()

    # Dollar-weighted acceptance rates
    adjustment_diagnostics["accepted_amount"] = (
        adjusted_ebitda["accepted_adjustments"]
    )

    adjustment_diagnostics["acceptance_rate_dollars"] = (
        adjustment_diagnostics["accepted_amount"] /
        adjustment_diagnostics["proposed_adjustment"].replace(
            0, float("nan")
        ) * 100
    )

    # Year-over-year growth in proposed adjustments
    adjustment_diagnostics["proposed_adjustment_growth_pct"] = (
        adjustment_diagnostics["proposed_adjustment"]
        .pct_change(fill_method=None) * 100
    ).replace(
        [float("inf"), float("-inf")],
        float("nan")
    )

    # Adjustment mix by category
    adj_mix_cat = adj_qual.groupby(
        "category", dropna=False
    ).agg(
        count=("adjustment_id", "count"),
        amount=("amount", "sum")
    )

    adj_mix_cat["concentration_pct"] = (
        adj_mix_cat["amount"] /
        adj_mix_cat["amount"].sum() * 100
    )

    adj_mix_cat = adj_mix_cat.sort_values(
        by="amount", ascending=False
    )

    # Adjustment mix by category and year
    adj_mix_cat_yr = adj_qual.pivot_table(
        index="category",
        columns="year",
        values="amount",
        aggfunc="sum",
        fill_value=0,
        dropna=False
    )

    # Adjustment mix by recurrence indicator
    adj_mix_ind = adj_qual.groupby(
        "recurrence_indicator", dropna=False
    ).agg(
        count=("adjustment_id", "count"),
        amount=("amount", "sum")
    )

    adj_mix_ind["concentration_pct"] = (
        adj_mix_ind["amount"] /
        adj_mix_ind["amount"].sum() * 100
    )

    adj_mix_ind = adj_mix_ind.sort_values(
        by="amount", ascending=False
    )

    # Management versus analyst classifications
    classification_comparison = adj_qual.groupby(
        "analyst_classification"
    ).agg(
        count=("adjustment_id", "count"),
        amount=("amount", "sum")
    )

    classification_comparison["pct_of_proposed_amount"] = (
            classification_comparison["amount"] /
            classification_comparison["amount"].sum() * 100
    )

    classification_comparison["pct_of_proposed_count"] = (
            classification_comparison["count"] /
            classification_comparison["count"].sum() * 100
    )

    # Largest individual proposed adjustments
    largest_adjustments = adj_qual[[
        "adjustment_id",
        "year",
        "amount",
        "description",
        "category",
        "recurrence_indicator",
        "analyst_classification"
    ]].sort_values(
        by="amount", ascending=False
    ).head(3)

    # Adjusted EBITDA sensitivity analysis
    ebitda_sensitivity = adjusted_ebitda[[
        "reported_ebitda",
        "accepted_adjustments"
    ]].copy()

    for rate in [0, 0.25, 0.50, 0.75, 1.00]:
        ebitda_sensitivity[f"accept_{int(rate * 100)}_pct"] = (
            ebitda_sensitivity["reported_ebitda"] +
            ebitda_sensitivity["accepted_adjustments"] * rate
        )

    # Potential duplicate adjustments
    duplicate_adjustment_ids = adj_qual.loc[
        adj_qual["adjustment_id"].duplicated(keep=False)
    ]

    potential_duplicate_adjustments = adj_qual.loc[
        adj_qual.duplicated(
            subset=["description", "year", "amount"],
            keep=False
        )
    ]

    # Analysis output
    print(
        "Adjustment Quality:\n"
        "\n"
        "Year-by-Year:\n"
        f"{adjustment_diagnostics}\n"
        "\n"
        "Categories:\n"
        f"{adj_mix_cat}\n"
        "\n"
        "Categories by Year:\n"
        f"{adj_mix_cat_yr}\n"
        "\n"
        "Recurrence Indicators:\n"
        f"{adj_mix_ind}\n"
        "\n"
        "Largest Individual Adjustments:\n"
        f"{largest_adjustments}\n"
        "\n"
        "Recurring Expenses Presented as Add-Backs:\n"
        f"{recurring_adjustments}\n"
        "\n"
        "Analyst Assessment of Management-Proposed Add-Backs:\n"
        f"{classification_comparison}\n"
        "\n"
        "Adjusted EBITDA Sensitivity Analysis:\n"
        f"{ebitda_sensitivity}\n"
    )

    return {
        "adj_qual": adj_qual,
        "recurring_adjustments": recurring_adjustments,
        "yearly_prop_addback": yearly_prop_addback,
        "adjustment_diagnostics": adjustment_diagnostics,
        "adj_mix_cat": adj_mix_cat,
        "adj_mix_ind": adj_mix_ind,
        "adj_mix_cat_yr": adj_mix_cat_yr,
        "classification_comparison": classification_comparison,
        "largest_adjustments": largest_adjustments,
        "ebitda_sensitivity": ebitda_sensitivity,
        "duplicate_adjustment_ids": duplicate_adjustment_ids,
        "potential_duplicate_adjustments": potential_duplicate_adjustments,
    }
