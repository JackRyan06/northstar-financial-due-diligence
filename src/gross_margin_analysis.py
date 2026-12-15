"""Analyze gross margin trends and customer margins."""

def analyze_gross_margin(gl_clean, merged_customer_data):
    """Analyze gross margin trends and customer margins."""
    gma = gl_clean[['account_category', 'amount', 'year', 'period']].copy()

    gma = gma.assign(
        revenue=lambda x: gma.loc[gma["account_category"] == "Revenue", ["amount"]],
        cogs=lambda x: gma.loc[gma["account_category"] == "COGS", ["amount"]]
    )

    gma = gma.drop(columns=["account_category","amount"])

    # Annual Trends
    gma_yr = gma.groupby("year").agg(
        revenue=("revenue", "sum"),
        cogs=("cogs", "sum"),
    )
    gma_yr = gma_yr.assign(
        gross_profit=lambda x: gma_yr["revenue"]-gma_yr["cogs"],
        gross_margin_pct=lambda x: round((x["gross_profit"]/gma_yr["revenue"])*100,2)
    )
    gma_yr['gross_margin_change_pp'] = (gma_yr['gross_margin_pct'].diff())

    # Monthly Trends
    gma_month = gma.groupby("period").agg(
        revenue=("revenue", "sum"),
        cogs=("cogs", "sum"),
    )
    gma_month = gma_month.assign(
        gross_profit=lambda x: gma_month["revenue"]-gma_month["cogs"],
        gross_margin_pct=lambda x: round((x["gross_profit"]/gma_month["revenue"])*100,2)
    )
    gma_month['gross_margin_change_pp'] = (gma_month['gross_margin_pct'].diff())

    # Customer Trends
    gma_customer = merged_customer_data.copy().drop(columns=[
        "entry_id", "transaction_date", "account_name", "department",
        "customer_name", "description", "industry", "region", "credit_terms_days","customer_since"])
    gma_customer = gma_customer.assign(
        revenue=lambda x: gma_customer.loc[gma_customer["account_category"] == "Revenue", ["amount"]],
        cogs=lambda x: gma_customer.loc[gma_customer["account_category"] == "COGS", ["amount"]]).drop(columns=["account_category","amount"])

    # by year
    gma_customer_yr = gma_customer.groupby(["customer_id", "year"]).agg(
        revenue=("revenue", "sum"),
        cogs=("cogs", "sum")
    )
    gma_customer_yr = gma_customer_yr.assign(
        gross_profit=lambda x: gma_customer_yr["revenue"]-gma_customer_yr["cogs"],
        gross_margin_pct=lambda x: round(100* (x["gross_profit"]/gma_customer_yr["revenue"]),2)
    )

    # by month
    gma_customer_month = gma_customer.groupby(["customer_id", "period"]).agg(
        revenue=("revenue", "sum"),
        cogs=("cogs", "sum")
    )
    gma_customer_month = gma_customer_month.assign(
        gross_profit=lambda x: gma_customer_month["revenue"]-gma_customer_month["cogs"],
        gross_margin_pct=lambda x: round(100* (x["gross_profit"]/gma_customer_month["revenue"]),2)
    )

    gma_cs_avg = gma_customer_yr.groupby("customer_id").agg(
        revenue=("revenue", "sum"),
        cogs=("cogs", "sum"),
        gross_profit=("gross_profit", "sum")
    )

    gma_cs_avg["gross_margin_pct"] = (
        gma_cs_avg["gross_profit"] / gma_cs_avg["revenue"] * 100
    )

    # Revenue Thresholds
    high_rev_threshold = gma_cs_avg["revenue"].quantile(.9)
    low_rev_threshold = gma_cs_avg["revenue"].quantile(.1)

    # GM Thresholds
    high_gm_threshold = gma_cs_avg["gross_margin_pct"].quantile(.9)
    low_gm_threshold = gma_cs_avg["gross_margin_pct"].quantile(.1)

    # Customers by Rev and GM
    print("GM Trends over Time:  \n"
          f"{gma_yr}\n"
          f"{gma_month}\n"
          f"{gma_customer_yr}\n"
          f"{gma_customer_month}\n")
    print("High Revenue, Weak Margins:  \n"
          f"{gma_cs_avg.loc[(gma_cs_avg["revenue"] >= high_rev_threshold) &
                       (gma_cs_avg["gross_margin_pct"] <= low_gm_threshold)].sort_values(
            by="gross_margin_pct", ascending=False
            )}\n"
          f"\n"
          f"Highest and Lowest Margin Meaningful Customers:  \n"
          f"{gma_cs_avg.loc[(gma_cs_avg["revenue"] >= low_rev_threshold)].sort_values(by="gross_margin_pct", ascending=False).head(3)}\n"
          f"{gma_cs_avg.loc[(gma_cs_avg["revenue"] >= low_rev_threshold)].sort_values(by="gross_margin_pct", ascending=True).head(3)}"
    )

    return {
        "gma_yr": gma_yr,
        "gma_month": gma_month,
        "gma_customer_yr": gma_customer_yr,
        "gma_customer_month": gma_customer_month,
        "gma_cs_avg": gma_cs_avg,
        "high_rev_threshold": high_rev_threshold,
        "low_rev_threshold": low_rev_threshold,
        "high_gm_threshold": high_gm_threshold,
        "low_gm_threshold": low_gm_threshold,
    }
