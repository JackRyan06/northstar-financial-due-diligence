
"""Analyze year-end headcount, hires, and annualized payroll."""

import pandas as pd


def analyze_payroll(emp_clean, yr_growth):
    """Analyze year-end headcount, hires, and annualized payroll."""

    # Prepare employee data
    hc = emp_clean.copy()

    hc["hire_date"] = pd.to_datetime(
        hc["hire_date"], format="%Y-%m-%d"
    )

    hc["termination_date"] = pd.to_datetime(
        hc["termination_date"], format="%Y-%m-%d"
    )

    # Calculate year-end employee populations
    headcounts = {}

    for year in [2023, 2024, 2025]:
        year_end = pd.Timestamp(f"{year}-12-31")

        headcounts[year] = hc.loc[
            (hc["hire_date"] <= year_end) &
            (
                hc["termination_date"].isna() |
                (hc["termination_date"] > year_end)
            )
        ].copy().sort_values("hire_date")

    hc23 = headcounts[2023]
    hc24 = headcounts[2024]
    hc25 = headcounts[2025]

    # Department-level year-end headcounts
    hcs = pd.concat(
        [
            df.groupby("department")["employee_id"]
            .nunique()
            .rename(str(year))
            for year, df in headcounts.items()
        ],
        axis=1
    ).fillna(0).astype(int).reset_index()

    hcs.loc["Total"] = hcs.sum(numeric_only=True)
    hcs.loc["Total", "department"] = "Total"

    # Annual hiring and termination activity
    headcount_movements = []

    for year in [2023, 2024, 2025]:
        year_start = pd.Timestamp(f"{year}-01-01")
        year_end = pd.Timestamp(f"{year}-12-31")

        hires = hc.loc[
            (hc["hire_date"] >= year_start) &
            (hc["hire_date"] <= year_end)
        ]["employee_id"].nunique()

        terminations = hc.loc[
            (hc["termination_date"] >= year_start) &
            (hc["termination_date"] <= year_end)
        ]["employee_id"].nunique()

        headcount_movements.append({
            "year": str(year),
            "hires": hires,
            "terminations": terminations,
            "net_hires": hires - terminations,
            "ending_headcount": headcounts[year]["employee_id"].nunique()
        })

    headcount_movements = pd.DataFrame(headcount_movements)

    hires_2025 = headcount_movements.loc[
        headcount_movements["year"] == "2025",
        "hires"
    ].iloc[0]

    terminations_2025 = headcount_movements.loc[
        headcount_movements["year"] == "2025",
        "terminations"
    ].iloc[0]

    # Annualized year-end salary and payroll
    salary_growth = pd.DataFrame([
        {
            "year": str(year),
            "avg_salary": df["base_salary"].mean(),
            "total_payroll": df["base_salary"].sum(),
            "headcount": df["employee_id"].nunique()
        }
        for year, df in headcounts.items()
    ]).sort_values("year")

    salary_growth["payroll_growth"] = (
        salary_growth["total_payroll"].diff()
    )

    salary_growth["pct_change_payroll"] = (
        salary_growth["total_payroll"].pct_change() * 100
    )

    # Merge revenue, payroll, and headcount
    salary_rev_growth = pd.merge(
        yr_growth,
        salary_growth,
        on="year",
        validate="one_to_one"
    ).sort_values("year").reset_index(drop=True)

    salary_rev_growth = salary_rev_growth.rename(columns={
        "dollar_change": "rev_growth",
        "pct_change": "pct_change_rev"
    })

    # Headcount growth
    salary_rev_growth["headcount_growth_pct"] = (
        salary_rev_growth["headcount"].pct_change() * 100
    )

    # Revenue per year-end employee
    salary_rev_growth["revenue_per_employee"] = (
        salary_rev_growth["revenue"] /
        salary_rev_growth["headcount"].replace(0, float("nan"))
    )

    # Annualized payroll relative to annual revenue
    salary_rev_growth["annualized_payroll_pct_of_revenue"] = (
        salary_rev_growth["total_payroll"] /
        salary_rev_growth["revenue"].replace(0, float("nan")) * 100
    )

    # Difference between payroll and revenue growth
    salary_rev_growth["payroll_rev_growth_gap_pp"] = (
        salary_rev_growth["pct_change_payroll"] -
        salary_rev_growth["pct_change_rev"]
    )

    # Average salary growth
    salary_rev_growth["avg_salary_growth_pct"] = (
        salary_rev_growth["avg_salary"].pct_change() * 100
    )

    # Department-level annualized payroll
    department_payroll = pd.concat(
        [
            df.assign(year=str(year))
            for year, df in headcounts.items()
        ],
        ignore_index=True
    )

    department_payroll = department_payroll.groupby(
        ["year", "department"]
    ).agg(
        headcount=("employee_id", "nunique"),
        avg_salary=("base_salary", "mean"),
        annualized_payroll=("base_salary", "sum")
    ).reset_index()

    department_payroll["payroll_concentration_pct"] = (
        department_payroll["annualized_payroll"] /
        department_payroll.groupby("year")[
            "annualized_payroll"
        ].transform("sum").replace(0, float("nan")) * 100
    )

    department_payroll = department_payroll.sort_values(
        ["year", "annualized_payroll"],
        ascending=[True, False]
    )

    # Department payroll comparison by year
    department_payroll_yr = department_payroll.pivot_table(
        index="department",
        columns="year",
        values="annualized_payroll",
        aggfunc="sum",
        fill_value=0
    )

    department_payroll_yr["payroll_growth_2025_pct"] = (
        (
            department_payroll_yr["2025"] /
            department_payroll_yr["2024"].replace(0, float("nan"))
        ) - 1
    ) * 100

    # Analysis output
    print(
        "Headcount and Payroll Analysis:\n"
        "\n"
        "Year-End Headcounts:\n"
        f"{hcs}\n"
        "\n"
        "Annual Hires and Terminations:\n"
        f"{headcount_movements}\n"
        "\n"
        "Revenue, Salary, and Headcount Growth:\n"
        f"{salary_rev_growth}\n"
        "\n"
        "Department-Level Payroll:\n"
        f"{department_payroll}\n"
        "\n"
        "Department Payroll by Year:\n"
        f"{department_payroll_yr}\n"
    )

    return {
        "hc23": hc23,
        "hc24": hc24,
        "hc25": hc25,
        "hcs": hcs,
        "hires_2025": hires_2025,
        "terminations_2025": terminations_2025,
        "salary_growth": salary_growth,
        "salary_rev_growth": salary_rev_growth,
        "headcount_movements": headcount_movements,
        "department_payroll": department_payroll,
        "department_payroll_yr": department_payroll_yr,
    }
