
"""Assemble the annual due diligence scorecard."""

import pandas as pd
pd.set_option('display.max_columns', None)

def build_kpi_summary(
        cs_classify,
        adjusted_ebitda,
        salary_rev_growth,
        gma_yr,
        customer_concentrations
):
    """Assemble the annual due diligence scorecard."""

    # Prepare annual financial data
    adjusted_ebitda_df = adjusted_ebitda.reset_index()
    salary_rev_growth = salary_rev_growth.copy()
    gma_yr_df = gma_yr.reset_index()

    adjusted_ebitda_df["year"] = (
        adjusted_ebitda_df["year"].astype(int)
    )

    salary_rev_growth["year"] = (
        salary_rev_growth["year"].astype(int)
    )

    gma_yr_df["year"] = gma_yr_df["year"].astype(int)

    # Merge EBITDA, revenue, and payroll metrics
    kpi_summary = pd.merge(
        adjusted_ebitda_df,
        salary_rev_growth.drop(columns=["revenue"]),
        on="year",
        validate="one_to_one"
    )

    # Incorporate gross profit and margin metrics
    kpi_summary = kpi_summary.merge(
        gma_yr_df[[
            "year",
            "gross_profit",
            "gross_margin_pct",
            "gross_margin_change_pp"
        ]],
        on="year",
        validate="one_to_one"
    )

    kpi_summary = (
        kpi_summary.sort_values("year")
        .reset_index(drop=True)
    )

    # Reported EBITDA growth
    kpi_summary["reported_ebitda_growth_pct"] = (
        kpi_summary["reported_ebitda"].pct_change() * 100
    )

    # Adjusted EBITDA growth
    kpi_summary["adjusted_ebitda_growth_pct"] = (
        kpi_summary["adjusted_ebitda"].pct_change() * 100
    )

    # Accepted adjustments as a percentage of adjusted EBITDA
    kpi_summary["adjustment_reliance_pct"] = (
        kpi_summary["accepted_adjustments"] /
        kpi_summary["adjusted_ebitda"].replace(
            0, float("nan")
        ) * 100
    )

    # Revenue per employee growth %
    kpi_summary['revenue_per_employee_growth_pct'] = (
        kpi_summary['revenue_per_employee'].pct_change() * 100
    )

    # Organize annual KPI scorecard
    kpi_summary = kpi_summary[[

        # Revenue
        "year",
        "revenue",
        "pct_change_rev",

        # Gross profit and margins
        "gross_profit",
        "gross_margin_pct",
        "gross_margin_change_pp",

        # Reported EBITDA
        "reported_ebitda",
        "reported_ebitda_growth_pct",
        "reported_ebitda_margin",

        # Adjusted EBITDA and adjustment reliance
        "accepted_adjustments",
        "adjusted_ebitda",
        "adjusted_ebitda_growth_pct",
        "adjusted_ebitda_margin",
        "ebitda_uplift_pct",
        "margin_uplift_pp",
        "adjustment_reliance_pct",

        # Headcount and annualized payroll
        "headcount",
        "headcount_growth_pct",
        "total_payroll",
        "pct_change_payroll",
        "avg_salary",
        "avg_salary_growth_pct",

        # Labor efficiency
        "revenue_per_employee",
        "revenue_per_employee_growth_pct",
        "annualized_payroll_pct_of_revenue",
        "payroll_rev_growth_gap_pp"
    ]]

    # Customer populations
    active_2024 = cs_classify["2024_revenue"] > 0
    active_2025 = cs_classify["2025_revenue"] > 0

    existing_customers = cs_classify.loc[
        active_2025,
        "customer_id"
    ].nunique()

    # Customer counts and movements
    customer_kpis = {
        "active_customers_2024": cs_classify.loc[
            active_2024,
            "customer_id"
        ].nunique(),

        "active_customers_2025": existing_customers,

        "new_customers_2025": cs_classify.loc[
            cs_classify["class"] == "New",
            "customer_id"
        ].nunique(),

        "lost_customers_2025": cs_classify.loc[
            cs_classify["class"] == "Lost",
            "customer_id"
        ].nunique(),

        "retained_customers_2025": cs_classify.loc[
            active_2024 & active_2025,
            "customer_id"
        ].nunique()
    }

    # Customer retention rate
    customer_kpis["customer_retention_pct"] = (
        customer_kpis["retained_customers_2025"] /
        customer_kpis["active_customers_2024"] * 100
        if customer_kpis["active_customers_2024"] > 0
        else float("nan")
    )

    # Prior-year customer cohort
    prior_customers = cs_classify.loc[
        active_2024
    ].copy()

    prior_revenue = prior_customers["2024_revenue"].sum()

    # Net revenue retention
    customer_kpis["net_revenue_retention_pct"] = (
        prior_customers["2025_revenue"].sum() /
        prior_revenue * 100
        if prior_revenue > 0
        else float("nan")
    )

    # Gross revenue retention
    customer_kpis["gross_revenue_retention_pct"] = (
        prior_customers[[
            "2024_revenue",
            "2025_revenue"
        ]].min(axis=1).clip(lower=0).sum() /
        prior_revenue * 100
        if prior_revenue > 0
        else float("nan")
    )

    # Industry revenue concentration
    industry_concentration_pct = (
        customer_concentrations /
        customer_concentrations.sum().replace(
            0, float("nan")
        ) * 100
    )

    # Analysis output
    print(
        "Annual Due Diligence Scorecard:\n"
        "\n"
        "Annual Financial and Operational KPIs:\n"
        f"{kpi_summary}\n"
        "\n"
        f"Active Customers in 2025: {existing_customers}\n"
        "\n"
        "Customer Retention and Movement KPIs:\n"
        f"{pd.Series(customer_kpis)}\n"
        "\n"
        "Industry Revenue Concentration:\n"
        f"{customer_concentrations.sort_values(by='2025', ascending=False)}\n"
        "\n"
        "Industry Revenue Concentration Percentages:\n"
        f"{industry_concentration_pct.sort_values(by='2025', ascending=False)}\n"
    )

    return {
        "kpi_summary": kpi_summary,
        "existing_customers": existing_customers,
        "customer_concentrations": customer_concentrations,
        "customer_kpis": customer_kpis,
        "industry_concentration_pct": industry_concentration_pct,
    }
