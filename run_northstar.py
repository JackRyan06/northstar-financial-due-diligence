"""Run the Northstar practice analysis from source CSVs to the KPI summary."""

from pathlib import Path

from src.adjustment_quality import analyze_adjustment_quality
from src.customer_analysis import analyze_customers
from src.data_cleaning import clean_data
from src.data_validation import load_data
from src.ebitda_analysis import analyze_ebitda
from src.gl_reconciliation import reconcile_gl
from src.gross_margin_analysis import analyze_gross_margin
from src.headcount_payroll import analyze_payroll
from src.kpi_summary import build_kpi_summary
from src.qoe_adjustments import calculate_adjusted_ebitda
from src.revenue_trends import analyze_revenue
from src.automated_findings import generate_findings


def run_analysis(data_dir=None):
    """Return the analysis tables by section, using CSVs in the data directory by default."""
    data_dir = Path(__file__).resolve().parent / "data" if data_dir is None else Path(data_dir)
    data = load_data(data_dir)
    cleaned = clean_data(data["gl"], data["cs"], data["emp"], data["adj"])
    reconciliation = reconcile_gl(cleaned["gl_clean"], data["mf"])
    revenue = analyze_revenue(reconciliation["gl_clean"], reconciliation["gl_mf"])
    customers = analyze_customers(revenue["gl_clean"], cleaned["cs_clean"])
    margin = analyze_gross_margin(revenue['gl_clean'], customers["merged_customer_data"])
    ebitda = analyze_ebitda(reconciliation["merged_summary"])
    qoe = calculate_adjusted_ebitda(cleaned["adj_clean"], reconciliation["merged_summary"])
    adjustment_quality = analyze_adjustment_quality(qoe["adj_clean"], qoe["adjusted_ebitda"])
    payroll = analyze_payroll(cleaned["emp_clean"], revenue["yr_growth"])
    scorecard = build_kpi_summary(
        customers["cs_classify"],
        qoe["adjusted_ebitda"],
        payroll["salary_rev_growth"],
        margin["gma_yr"],
        customers["customer_concentrations"],
    )
    findings = generate_findings(
        scorecard,
        reconciliation,
        adjustment_quality,
        customers
    )

    return {
        "validation": data,
        "cleaning": cleaned,
        "reconciliation": reconciliation,
        "revenue": revenue,
        "customers": customers,
        "gross_margin": margin,
        "ebitda": ebitda,
        "qoe_adjustments": qoe,
        "adjustment_quality": adjustment_quality,
        "payroll": payroll,
        "scorecard": scorecard,
        'findings': findings,
    }


if __name__ == "__main__":
    from src.final_qoe_report import create_final_qoe_report

    results = run_analysis()
    report = create_final_qoe_report(results, Path(__file__).resolve().parent / "outputs")
    print(f"Report saved to {report}")
