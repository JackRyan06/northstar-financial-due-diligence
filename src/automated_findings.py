"""Generate automated financial due diligence findings."""

import pandas as pd


def generate_findings(scorecard, reconciliation, adjustment_quality, customers):
    """Identify financial trends, risks, and due diligence findings."""

    findings = []

    kpi = scorecard["kpi_summary"].copy().sort_values('year')
    customer_kpis = scorecard['customer_kpis']
    merged_summary = reconciliation['merged_summary']
    rev_24 = customers['rev_24']
    rev_25 = customers['rev_25']
    industry_concentration = scorecard['industry_concentration_pct']
    adjustment_diagnostics = adjustment_quality['adjustment_diagnostics']
    adj_mix_ind = adjustment_quality['adj_mix_ind']
    classification_comparison = adjustment_quality['classification_comparison']

    revenue_2025 = kpi.loc[
        kpi['year'] == 2025,
        'revenue'
    ].iloc[0]

    revenue_2024 = kpi.loc[
        kpi['year'] == 2024,
        'revenue'
    ].iloc[0]

    for _, row in kpi.iterrows():

        # Revenue Deterioration
        if row['pct_change_rev'] < 0:
            findings.append({
                'finding_id': f'F001-{int(row["year"])}',
                'category': 'Revenue',
                'severity': 'High',
                'period': int(row['year']),

                'finding': (
                    f"Revenue deteriorated by "
                    f'{abs(row['pct_change_rev']):.2f}%'
                ),

                'financial_impact': (
                    f'Revenue decreased to '
                    f'${row['revenue']:,.2f}.'
                ),

                'recommendation': (
                    'Investigate changes in customers and '
                    'their profitability.'
                ),

                'source': 'revenue_trends'
            }),

        # Gross Margin Compression
        if row["gross_margin_change_pp"] <= -1:
            findings.append({
                "finding_id": f"F007-{int(row["year"])}",
                "category": "Profitability",
                "severity": "Medium",
                "period": int(row["year"]),

                "finding": (
                    f"Gross margin declined by "
                    f"{abs(row['gross_margin_change_pp']):.2f} "
                    f"percentage points."
                ),

                "financial_impact": (
                    f"Gross margin decreased to "
                    f"{row['gross_margin_pct']:.2f}%."
                ),

                "recommendation": (
                    "Investigate COGS growth, pricing, and "
                    "changes in customer profitability."
                ),

                "source": "gross_margin_analysis"
            })

        # EBITDA Deterioration
        if row['reported_ebitda_growth_pct'] <= -20:
            findings.append({
                'finding_id': f'F008-{int(row["year"])}',
                'category': 'Profitability',
                'severity': 'High',
                'period': int(row["year"]),

                'finding': (
                    f'EBITDA deteriorated by '
                    f'{abs(row["reported_ebitda_growth_pct"]):.2f}% '
                    f'in {int(row['year'])}.'
                ),

                'financial_impact': (
                    f'Reported EBITDA fell to '
                    f'${row['reported_ebitda']:,.2f} in {int(row['year'])}.'
                ),

                'recommendation': (
                    f'Investigate changes in customers and '
                    f'their profitability. Additionally, investigate COGS, operating expenses, and margin deterioration.'
                ),

                'source': 'kpi_summary'
            })

        # Divergence in earnings trends
        if (row['reported_ebitda_growth_pct'] < 0 and row['adjusted_ebitda_growth_pct'] > 0):
            findings.append({
                'finding_id': f'F009-{int(row["year"])}',
                'category': 'Profitability',
                'severity': 'High',
                'period': int(row["year"]),

                'finding': (
                    f'Divergence in {int(row["year"])} earnings trends. '
                    f'Reported EBITDA fell by {abs(row['reported_ebitda_growth_pct']):.2f}% '
                    f'while adjusted EBITDA growth was {abs(row['adjusted_ebitda_growth_pct']):.2f}%.'
                ),

                'financial_impact': (
                    f'{int(row['year'])} reported EBITDA was ${(row['reported_ebitda']):,.2f} '
                    f'while adjusted EBITDA was ${row['adjusted_ebitda']:,.2f}.'
                ),

                'recommendation': (
                    'Investigate internal reporting and which transactions are included/excluded from internal EBITDA calculation. Investigate the sustainability of these EBITDA adjustments.'
                ),

                'source': 'kpi_summary'
            })

        #Reliance on accepted add-backs
        if row['adjustment_reliance_pct'] > 30:
            findings.append({
                'finding_id': f'F012-{int(row["year"])}',
                'category': 'Adjustments',
                'severity': 'High',
                'period': int(row["year"]),

                'finding': (
                    f'{int(row['year'])} provisionally accepted adjustments were {row["adjustment_reliance_pct"]:.2f}% '
                    f'of adjusted EBITDA.'
                ),

                'financial_impact': (
                  f'${row['accepted_adjustments']:,.2f} of ${row['adjusted_ebitda']:,.2f} adjusted EBITDA in {int(row['year'])} '
                  f'were provisionally accepted adjustments.'
                ),

                "recommendation": (
                    "Independently substantiate provisionally accepted add-backs "
                    "and assess the sensitivity of normalized earnings to their exclusion."
                ),

                'source': 'kpi_summary'
            })

        #Disproportionate payroll growth
        if row['payroll_rev_growth_gap_pp'] > 5:
            findings.append({
                'finding_id': f'F015-{int(row["year"])}',
                'category': 'Payroll',
                'severity': 'High',
                'period': int(row["year"]),

                'finding': (
                    f'In {int(row['year'])}, annualized payroll growth exceeded revenue growth by '
                    f'{row['payroll_rev_growth_gap_pp']:.2f} percentage points.'
                ),

                'financial_impact': (
                    f'Annualized payroll grew by {row['pct_change_payroll']:.2f}% in {int(row['year'])}, '
                    f'while revenue only grew by {row['pct_change_rev']:.2f}%.'
                ),

                'recommendation': (
                    'Investigate changes in headcount, salary adjustments, and promotions.'
                ),

                'source': 'kpi_summary'
            })

        #Labor efficiency deterioration
        if row['revenue_per_employee_growth_pct'] <= -10:
            findings.append({
                'finding_id': f'F016-{int(row["year"])}',
                'category': 'Payroll',
                'severity': 'Medium',
                'period': int(row["year"]),

                'finding': (
                    f'Labor efficiency deterioration is evident. '
                    f'In {int(row['year'])}, revenue per year-end employee declined by {abs(row['revenue_per_employee_growth_pct']):.2f}%.'
                ),

                'financial_impact': (
                    f'Revenue per year-end employee fell to ${row['revenue_per_employee']:,.2f} in {int(row['year'])}.'
                ),

                'recommendation': (
                    'Investigate changes in headcount and employee productivity.'
                ),

                'source': 'kpi_summary'
            })

        # Disproportionate headcount expansion
        headcount_growth_gap = (
                row["headcount_growth_pct"] -
                row["pct_change_rev"]
        )

        if headcount_growth_gap > 10:
            findings.append({
                "finding_id": f"F017-{int(row['year'])}",
                "category": "Payroll",
                "severity": "Medium",
                "period": int(row["year"]),

                "finding": (
                    f"Headcount growth exceeded revenue growth by "
                    f"{headcount_growth_gap:.2f} percentage points."
                ),

                "financial_impact": (
                    f"Headcount increased by "
                    f"{row['headcount_growth_pct']:.2f}%, "
                    f"while revenue increased by "
                    f"{row['pct_change_rev']:.2f}%."
                ),

                "recommendation": (
                    "Evaluate staffing requirements, workforce utilization, "
                    "and whether headcount expansion is supported by "
                    "anticipated revenue growth."
                ),

                "source": "kpi_summary"
            })


    # Customer Retention
    if customer_kpis['customer_retention_pct'] < 95:
        findings.append({
            "finding_id": "F002",
            'category': 'Customers',
            'severity': 'Medium',
            'period': '2025',

            'finding': (
                f'Customer retention rate was '
                f'{customer_kpis["customer_retention_pct"]:.2f}%.'
            ),

            'financial_impact': (
                f'{customer_kpis['lost_customers_2025']:.0f} '
                f'prior-year customers lost.'
            ),

            'recommendation': (
                'Investigate changes in customers and '
                'their profitability.'
            ),

            'source': 'kpi_summary'
        })

    # NRR
    if customer_kpis['net_revenue_retention_pct'] < 100:
        findings.append({
            "finding_id": "F003",
            'category': 'Customers',
            'severity': 'Medium',
            'period': '2025',

            'finding': (
                f'Existing customer revenue contraction.  '
                f'NRR was '
                f'{customer_kpis["net_revenue_retention_pct"]:.2f}%'
            ),

            'financial_impact': (
                f'Revenue from the prior year customer cohort '
                f'contracted by '
                f'{100 - customer_kpis["net_revenue_retention_pct"]:.2f}%.'
            ),

            'recommendation': (
                'Investigate changes in customers and '
                'their profitability.'
            ),

            'source': 'kpi_summary'
        })

    # GRR
    if customer_kpis['gross_revenue_retention_pct'] < 95:
        findings.append({
            "finding_id": "F004",
            'category': 'Customers',
            'severity': 'Medium',
            'period': '2025',

            'finding': (
                f'Customer revenue erosion is evident. Erosion occurred before expansion from retained customers, '
                f'GRR was '
                f'{customer_kpis['gross_revenue_retention_pct']:.2f}%.'
            ),

            'financial_impact': (
                f'Gross revenue from the prior year customer cohort '
                f'contracted by '
                f'{100 - customer_kpis['gross_revenue_retention_pct']:.2f}%.'
            ),

            'recommendation': (
                'Investigate changes in customers and '
                'their profitability.'
            ),

            'source': 'kpi_summary'
        })

    # Industry Concentrations
    for industry, row in industry_concentration.iterrows():
        for year in industry_concentration.columns:
            if row[year] > 20:
                findings.append({
                    'finding_id': f'F005-{year}-{industry}',
                    'category': 'Customers',
                    'severity': 'Medium',
                    'period': f'{int(year)}',

                    'finding': (
                        f'{industry} exceeded the 20% '
                        f'industry concentration threshold. '
                    ),

                    'financial_impact': (
                        f'{industry} accounted for '
                        f'{row[year]:.2f}% of matched customer revenue.'
                    ),

                    'recommendation': (
                        f'Evaluate exposure to the {industry} industry '
                        f'and potential sector-specific demand risks.'
                    ),

                    'source': 'customer_analysis'
                })

    # 2024 Specific Customer Concentration
    for _, row in rev_24.iterrows():


        concentration = (
            row['2024_revenue']/revenue_2024
        ) * 100

        # Single Customer's Revenue Exceeds 10% of Total Revenue
        if concentration > 10:
            findings.append({
                "finding_id": f"F006-2024-{row['customer_id']}",
                'category': 'Customers',
                'severity': 'High',
                'period': '2024',

                'finding': (
                    f"{row['customer_id']}'s revenue exceeds "
                    f'10% of total 2024 revenue.'
                ),

                "financial_impact": (
                    f"The customer generated ${row['2024_revenue']:,.2f} "
                    f"in 2024 revenue, representing {concentration:.2f}% "
                    f"of total consolidated revenue of ${revenue_2024:,.2f}."
                ),

                'recommendation': (
                    'Investigate changes in other customers and '
                    'their profitability.'
                ),

                'source': 'kpi_summary'
            })

    # 2025 Specific Customer Concentration
    for _, row in rev_25.iterrows():


        concentration = (
            row['2025_revenue']/revenue_2025
        ) * 100

        # Single Customer's Revenue Exceeds 10% of Total Revenue
        if concentration > 10:
            findings.append({
                "finding_id": f"F006-2025-{row['customer_id']}",
                'category': 'Customers',
                'severity': 'High',
                'period': '2025',

                'finding': (
                    f"{row['customer_id']}'s revenue exceeds "
                    f'10% of total 2025 revenue.'
                ),

                "financial_impact": (
                    f"The customer generated ${row['2025_revenue']:,.2f} "
                    f"in 2025 revenue, representing {concentration:.2f}% "
                    f"of total consolidated revenue of ${revenue_2025:,.2f}."
                ),

                'recommendation': (
                    'Investigate changes in other customers and '
                    'their profitability.'
                ),

                'source': 'kpi_summary'
            })

    # Reconciliation Discrepancies
    for _, row in merged_summary.iterrows():
        if abs(row['ebitda_diff']) > 1000:
            findings.append({
                'finding_id': f'F010-{row['period']}',
                'category': 'GL Reconciliation',
                'severity': 'Medium',
                'period': f'{(row['period'])}',

                'finding': (
                    f'{row['period']} has an absolute EBITDA difference of ${abs(row['ebitda_diff']):,.2f} '
                ),

                "financial_impact": (
                    f"Reported EBITDA was "
                    f"${row['reported_ebitda']:,.2f}, "
                    f"compared with GL-calculated EBITDA of "
                    f"${row['calculated_ebitda']:,.2f}, "
                    f"resulting in a difference of "
                    f"${row['ebitda_diff']:,.2f}."
                ),

                'recommendation': (
                    'Investigate internal reporting and which transactions are included/excluded from internal EBITDA calculation.'
                ),

                'source': 'gl_reconciliation'
            })

    #Adjustment Diagnostics
    for year, row in adjustment_diagnostics.iterrows():
        if row['pct_of_reported_ebitda'] > 100:
            findings.append({
                'finding_id': f'F011-{year}',
                'category': 'Adjustments',
                'severity': 'High',
                'period': f'{year}',

                'finding': (
                    f'{year} has proposed adjustments of {row['pct_of_reported_ebitda']:.2f}% of '
                    f'reported EBITDA.'
                ),

                'financial_impact': (
                    f'{year} has ${row['proposed_adjustment']:,.2f} of '
                    f'proposed adjustments, with '
                    f'${row['accepted_amount']:,.2f} being provisionally accepted.'
                ),

                'recommendation': (
                    'Investigate internal reporting and which transactions are included/excluded from internal EBITDA calculation. Request supporting documentation for proposed add-backs'
                ),

                'source': 'adjustment_quality'
            })

    # Recurring expense add-backs
    if (
            "Recurring" in adj_mix_ind.index
            and adj_mix_ind.loc["Recurring", "concentration_pct"] > 20
    ):
        findings.append({
            'finding_id': 'F013',
            'category': 'Adjustments',
            'severity': 'High',
            'period': '2023 - 2025',

            'finding': (
                f'A significant portion ({adj_mix_ind.loc["Recurring", "concentration_pct"]:.2f}%) of proposed adjustments come from recurring expenses. '
            ),

            'financial_impact': (
                f'Management proposes that {adj_mix_ind.loc['Recurring', 'count']} recurring transactions, totalling ${adj_mix_ind.loc['Recurring', 'amount']:,.2f} '
                f'should be add-backs.'
            ),

            'recommendation': (
                'Investigate internal reporting standards, and why management believes these recurring expenses should be added back.'
            ),

            'source': 'adjustment_quality'
        })

    # Significant unresolved adjustments
    if (
            "Needs Review" in classification_comparison.index
            and classification_comparison.loc[
        "Needs Review", "pct_of_proposed_amount"
    ] > 20
    ):
        findings.append({
            "finding_id": "F014",
            "category": "Adjustments",
            "severity": "Medium",
            "period": "2023-2025",

            "finding": (
                f"{classification_comparison.loc['Needs Review', 'pct_of_proposed_amount']:.2f}% "
                f"of proposed adjustment dollars require further review."
            ),

            "financial_impact": (
                f"{classification_comparison.loc['Needs Review', 'count']} "
                f"proposed adjustments, totaling "
                f"${classification_comparison.loc['Needs Review', 'amount']:,.2f}, "
                f"have not been accepted or rejected."
            ),

            "recommendation": (
                "Request supporting documentation and management's "
                "rationale for the unresolved proposed adjustments."
            ),

            "source": "adjustment_quality"
        })

    # Construct findings table
    findings_df = pd.DataFrame(
        findings,
        columns=[
            "finding_id",
            "category",
            "severity",
            "period",
            "finding",
            "financial_impact",
            "recommendation",
            "source"
        ]
    )

    # Standardize period data type
    findings_df["period"] = findings_df["period"].astype(str)

    # Sort findings by severity
    severity_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3,
        "Informational": 4
    }

    findings_df["severity_rank"] = (
        findings_df["severity"].map(severity_order)
    )

    findings_df = findings_df.sort_values(
        ["severity_rank", "finding_id"]
    ).drop(
        columns=["severity_rank"]
    ).reset_index(drop=True)

    # Findings summaries
    findings_by_severity = (
        findings_df["severity"].value_counts()
        .reindex(severity_order.keys(), fill_value=0)
    )

    findings_by_category = (
        findings_df["category"].value_counts()
    )

    print("Automated Due Diligence Findings:")
    print(findings_df.to_string(index=False))

    print("\nFindings by Severity:")
    print(findings_by_severity)

    print("\nFindings by Category:")
    print(findings_by_category)

    return {
        "findings_df": findings_df,
        "findings_by_severity": findings_by_severity,
        "findings_by_category": findings_by_category
    }



