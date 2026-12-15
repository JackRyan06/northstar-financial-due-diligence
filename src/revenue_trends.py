"""Calculate annual and monthly revenue trends."""

def analyze_revenue(gl_clean, gl_mf):
    """Calculate annual and monthly revenue trends."""
    gl_clean = gl_clean.copy()
    gl_clean["year"] = gl_clean["transaction_date"].dt.strftime("%Y")

    # YoY Change
    rev_by_yr = gl_clean.pivot_table(
        index="year",
        columns="account_category",
        values="amount",
        aggfunc="sum"
    )
    yr_growth = rev_by_yr["Revenue"].reset_index(name="revenue")

    yr_growth["dollar_change"] = yr_growth["revenue"].diff()
    yr_growth["pct_change"] = yr_growth["revenue"].pct_change() * 100
    yr_growth = yr_growth.fillna(0)

    # Monthly Trends
    month_growth = gl_mf["calculated_revenue"].reset_index(name="revenue")
    month_growth["month"] = month_growth["period"]
    month_growth = month_growth.drop(columns=["period"])
    month_growth = month_growth.sort_values(by="month", ascending=True)
    month_growth["dollar_change"] = month_growth["revenue"].diff()
    month_growth["pct_change"] = month_growth["revenue"].pct_change() * 100
    month_growth = month_growth[["month", "revenue", "dollar_change", "pct_change"]]
    month_growth = month_growth.fillna(0)

    print(month_growth)
    print("Monthly Revenue Trends:  \n"
          "\n"
          "Highest Revenue Months:  \n"
          f"{month_growth.sort_values(by="revenue", ascending=False).iloc[0:3,0:2]} \n"
          f"\n"
          f"Lowest Revenue Months:  \n"
          f"{month_growth.sort_values(by="revenue", ascending=True).iloc[0:3,0:2]} \n"
          f"\n"
          f"Strongest Month-Over-Month Increase:  \n"
          f"{month_growth.sort_values(by="pct_change", ascending=False).iloc[0:3]} \n"
          f"\n"
          f"Strongest Month-Over-Month Decrease:  \n"
          f"{month_growth.sort_values(by="pct_change", ascending=True).iloc[0:3]} \n"
          )

    return {
        "gl_clean": gl_clean,
        "yr_growth": yr_growth,
        "month_growth": month_growth,
    }
