"""Analyze customer revenue, concentration, and retention."""

import pandas as pd


def analyze_customers(gl_clean, cs_clean):
    """Analyze customer revenue, concentration, and retention."""
    gl_customer_data = gl_clean.copy()
    gl_customer_data = gl_customer_data.dropna(subset=["customer_id"])
    merged_customer_data = pd.merge(
        gl_customer_data, cs_clean,
        on="customer_id",
        how="inner",
        validate="many_to_one"
    )
    merged_customer_data = merged_customer_data.drop(columns=["vendor_name"])

    top_customers = merged_customer_data[["customer_id", "amount", "account_category", "year", "industry"]]
    top_customers = top_customers[(top_customers["account_category"] == "Revenue")]
    top_customers = top_customers[top_customers["year"] != "2023"]
    top_customers = top_customers.drop(columns=["account_category"])

    rev_24 = top_customers[top_customers["year"] == "2024"]
    rev_24 = rev_24.drop(columns=["year"])
    rev_24 = rev_24.rename(columns={"amount": "revenue"})
    rev_24 = rev_24.groupby("customer_id")["revenue"].sum().reset_index(name="2024_revenue")

    rev_25 = top_customers[top_customers["year"] == "2025"]
    rev_25 = rev_25.drop(columns=["year"])
    rev_25 = rev_25.rename(columns={"amount": "revenue"})
    rev_25 = rev_25.groupby("customer_id")["revenue"].sum().reset_index(name="2025_revenue")

    customer_classify = pd.merge(rev_24, rev_25, on="customer_id", how="outer").fillna(0)
    cs_classify = pd.merge(
        customer_classify,
        cs_clean,
        on="customer_id",
        how="inner",
        validate='one_to_one'
    )
    cs_classify["revenue_change"] = cs_classify["2025_revenue"] - cs_classify["2024_revenue"]

    # growth/decline threshold == median of magnitude of change
    existing_customers = cs_classify.loc[
        (cs_classify["2024_revenue"] > 0) &
        (cs_classify["2025_revenue"] > 0)
        ].copy()

    existing_customers["growth_rate"] = (
            existing_customers["revenue_change"] /
            existing_customers["2024_revenue"]
    )

    growing_threshold = existing_customers.loc[
        existing_customers["growth_rate"] > 0,
        "growth_rate"
    ].median()

    decline_threshold = existing_customers.loc[
        existing_customers["growth_rate"] < 0,
        "growth_rate"
    ].median()

    cs_classify["month"] = pd.to_datetime(cs_classify["customer_since"]).dt.strftime("%Y-%m")
    cs_classify["class"] = "Existing"

    cs_classify.loc[
        (cs_classify["2024_revenue"] == 0) &
        (cs_classify["2025_revenue"] > 0),
        "class"
    ] = "New"

    cs_classify.loc[
        (cs_classify["2024_revenue"] > 0) &
        (cs_classify["2025_revenue"] == 0),
        "class"
    ] = "Lost"

    cs_classify.loc[
        (cs_classify["revenue_change"]/cs_classify["2024_revenue"] >= growing_threshold) &
        (cs_classify["class"] == "Existing"), "class"
    ] = "Existing-growth"
    cs_classify.loc[
        (cs_classify["revenue_change"]/cs_classify["2024_revenue"] <= decline_threshold) &
        (cs_classify["class"] == "Existing"), "class"
    ] = "Existing-decline"
    cs_classify.loc[
        (cs_classify["revenue_change"]/cs_classify["2024_revenue"] < growing_threshold) &
        (cs_classify["revenue_change"]/cs_classify["2024_revenue"] > decline_threshold) &
        (cs_classify["class"] == "Existing"), "class"
    ] = "Approximately flat"

    customer_concentrations = top_customers.pivot_table(index="industry", columns="year", values="amount", aggfunc="sum")
    industry_concentration_pct = (
                                         customer_concentrations /
                                         customer_concentrations.sum()
                                 ) * 100

    classification_summary = cs_classify.groupby("class").agg(
        customer_count=("customer_id", "nunique"),
        revenue_2024=("2024_revenue", "sum"),
        revenue_2025=("2025_revenue", "sum"),
        revenue_change=("revenue_change", "sum")
    )

    rev_24['concentration_pct'] = (
        rev_24['2024_revenue']/
        rev_24['2024_revenue'].sum()
    ) * 100

    rev_25['concentration_pct'] = (
        rev_25['2025_revenue']/
        rev_25['2025_revenue'].sum()
    ) * 100

    print("Top 10 Customers by Year:  \n"
          "\n"
          f"2024:  \n"
          f"{rev_24.sort_values(by="2024_revenue", ascending=False).iloc[0:10]} \n"
          f"2025:  \n"
          f"{rev_25.sort_values(by="2025_revenue", ascending=False).iloc[0:10]} \n"
          "\n"
          f"Largest Concentrations:  \n"
          f"{customer_concentrations}\n"
          f"\n"
          f'Industry Concentration Percentages:  \n'
          f'{industry_concentration_pct}  \n'
          f"{classification_summary} \n"

    )

    return {
        "merged_customer_data": merged_customer_data,
        "rev_24": rev_24,
        "rev_25": rev_25,
        "cs_classify": cs_classify,
        "customer_concentrations": customer_concentrations,
        'industry_concentration_pct': industry_concentration_pct,
        'classification_summary': classification_summary,
    }
