"""Northstar reporting. Python 3.12+ with pandas, python-docx, matplotlib and openpyxl."""

from pathlib import Path

import pandas as pd
from docx import Document
from docx.table import Table
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from matplotlib.figure import Figure
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

NAVY = "193650"
TEAL = "087775"
WIDTH = 6.95


def fmt(value, kind="usd"):
    """Input rates already use percentage units."""
    if pd.isna(value):
        return "—"
    if kind == "n":
        return f"{value:,.0f}"
    if kind == "pct":
        return f"{value:,.2f}%"
    if kind == "pp":
        return f"{value:+.2f} pp"
    if kind == "m":
        return f"${value / 1e6:,.2f}m"
    value = round(float(value), 2)
    return f"(${-value:,.2f})" if value < 0 else f"${abs(value):,.2f}"


def configure(doc):
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.left_margin = section.right_margin = Inches((8.5 - WIDTH) / 2)
    section.top_margin = section.bottom_margin = Inches(.82)
    section.header_distance = section.footer_distance = Inches(.4)
    section.different_first_page_header_footer = True
    for name, size, color in [("Normal", 10.5, "283C4A"), ("Heading 1", 21, NAVY),
                              ("Heading 2", 12, TEAL), ("Caption", 9, TEAL)]:
        style = doc.styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        style.font.italic = False
        style.paragraph_format.space_before = Pt(7 if name in ("Heading 2", "Caption") else 0)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.line_spacing = 1.08
    doc.styles["List Bullet"].paragraph_format.space_after = Pt(6)
    section.header.paragraphs[0].add_run("NORTHSTAR     /     FINANCIAL DUE DILIGENCE").font.size = Pt(9)
    foot = section.footer.paragraphs[0]
    foot.alignment = 2
    foot.add_run("SIMULATED ENGAGEMENT      /      QUALITY OF EARNINGS         •         ").font.size = Pt(8)
    page = OxmlElement("w:fldSimple")
    page.set(qn("w:instr"), "PAGE")
    foot._p.append(page)
    doc.core_properties.title = "Northstar Distribution Co. | Quality of Earnings"


def section(doc, title):
    doc.add_heading(title, 1).paragraph_format.page_break_before = True


def table(doc, caption, headers, rows, widths=None, *, left_align=False):
    """Widths are relative. Keep the header with its first data row."""
    doc.add_paragraph(caption, "Caption")
    grid = doc.add_table(rows=0, cols=len(headers))
    grid.autofit = False
    widths = widths or [1.6] + [1] * (len(headers) - 1)
    for col, weight in zip(grid.columns, widths, strict=True):
        col.width = Inches(WIDTH * weight / sum(widths))
    for i, values in enumerate([headers, *rows]):
        row = grid.add_row()
        props = row._tr.get_or_add_trPr()
        props.append(OxmlElement("w:cantSplit"))
        if not i:
            props.append(OxmlElement("w:tblHeader"))
        for j, (cell, value) in enumerate(zip(row.cells, values, strict=True)):
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), NAVY if not i else ("EAF1F5" if i % 2 else "F7F9FB"))
            cell._tc.get_or_add_tcPr().append(shade)
            p = cell.paragraphs[0]
            p.alignment = 2 if j and not left_align else 0
            pf = p.paragraph_format
            pf.space_before = pf.space_after = Pt(2.2)
            pf.line_spacing = 1
            pf.keep_with_next = not i
            run = p.add_run(str(value))
            run.font.size = Pt(9.5)
            run.bold = not i
            if not i:
                run.font.color.rgb = RGBColor.from_string("FFFFFF")
    doc.paragraphs[-1].paragraph_format.keep_with_next = True


def annual(doc, caption, frame, metrics):
    rows = [[label, *(fmt(x, kind) for x in frame[key])] for label, key, kind in metrics]
    table(doc, caption, ["Measure", *frame.index], rows, [2.05] + [1] * len(frame))


def chart(doc, folder, name, caption, panels, bars=False):
    """Panels contain a unit label and a frame indexed by month or year."""
    fig = Figure(figsize=(7, 1.75 if len(panels) == 1 else 3.25), layout="constrained")
    for ax, (unit, frame) in zip(fig.subplots(len(panels), 1, squeeze=False)[:, 0], panels):
        x = list(range(len(frame)))
        for j, (label, series) in enumerate(frame.items()):
            color = "#" + [NAVY, TEAL][j]
            if bars:
                ax.bar([v + (j - .5) * .33 for v in x], series, .32, color=color, label=label)
            else:
                ax.plot(x, series, color=color, linewidth=1.8, label=label)
        ticks = x if bars else x[::6] + [x[-1]]
        ax.set_xticks(ticks, [str(frame.index[i]) for i in ticks])
        ax.tick_params(labelsize=8, length=0, pad=5)
        ax.set_ylabel(unit, fontsize=9)
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DEE7EB")
        if frame.min().min() < 0:
            ax.axhline(0, color="#8193A0", linewidth=.8)
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1), ncol=2, frameon=False, fontsize=9)
    path = folder / (name + ".png")
    fig.savefig(path, dpi=200)
    doc.add_paragraph(caption, "Caption")
    doc.add_picture(str(path), width=Inches(WIDTH))


def create_title_page(doc, results):
    years = results["scorecard"]["kpi_summary"].year
    line = doc.add_paragraph()
    line.paragraph_format.space_before = Pt(120)

    for text, size, color in [
        ("FINANCIAL DUE DILIGENCE", 12, TEAL),
        ("Quality of Earnings", 36, NAVY),
        ("Northstar Distribution Co.", 21, NAVY),
        (f"Fiscal years {years.min()}–{years.max()}   /   USD", 13, TEAL),
    ]:
        run = line.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)
        line = doc.add_paragraph()

    # Author
    line.paragraph_format.space_before = Pt(12)
    run = line.add_run("Prepared by Jack Ryan")
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor.from_string(NAVY)

    # Project designation
    line = doc.add_paragraph()
    run = line.add_run("Independent Portfolio Project")
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor.from_string("64748B")

    # Engagement disclosure
    line = doc.add_paragraph()
    line.paragraph_format.space_before = Pt(80)
    line.add_run("Simulated engagement").bold = True

    doc.add_paragraph(
        "Northstar is fictional. All financial and operating records are synthetic. "
        "The analysis provides no audit assurance or investment recommendation."
    )


def change(value):
    """Describe a signed percentage change without reversing the sign twice."""
    if pd.isna(value):
        return "had no comparable growth rate"
    if not value:
        return "was unchanged"
    return ("grew by " if value > 0 else "fell by ") + fmt(abs(value), "pct")


def create_executive_summary(doc, r):
    section(doc, "Executive Summary")
    kpi = r["scorecard"]["kpi_summary"].set_index("year").sort_index()
    first, prior, year = kpi.index[0], kpi.index[-2], kpi.index[-1]
    k = kpi.loc[year]
    c = r["scorecard"]["customer_kpis"]
    a = r["adjustment_quality"]
    diagnostics = a["adjustment_diagnostics"].loc[year]
    unresolved = r["qoe_adjustments"]["adjusted_ebitda"].at[year, "Needs Review"]
    recurring = a["adj_mix_ind"].concentration_pct.get("Recurring", 0)
    diff = r["reconciliation"]["merged_summary"].ebitda_diff
    net = diff.sum()
    gap = k.payroll_rev_growth_gap_pp
    gm = k.gross_margin_change_pp
    nrr = c["net_revenue_retention_pct"]
    direction = "fell" if gm < 0 else "rose"
    margin = f"{direction} by {abs(gm):.2f} percentage points to" if gm else "held at"
    doc.add_paragraph(
        f"This analysis evaluates Northstar’s financial performance, earnings quality, customer revenue "
        f"sustainability, and workforce costs for {first}–{year}. In {year}, Northstar’s general ledger "
        f"revenue {change(k.pct_change_rev)} to ${k.revenue / 1e6:,.1f} million. Gross margin {margin} "
        f"{k.gross_margin_pct:.2f}%."
    )
    divergence = k.reported_ebitda_growth_pct < 0 < k.adjusted_ebitda_growth_pct
    support = (" Independent substantiation is particularly important for Northstar, as reported earnings "
               "deteriorated while adjusted earnings suggest improvement." if divergence else "")
    reliance = (", indicating substantial dependence on management’s normalization assumptions"
                if k.adjustment_reliance_pct > 30 else "")
    doc.add_paragraph(
        f"Management-reported EBITDA {change(k.reported_ebitda_growth_pct)} to {fmt(k.reported_ebitda)}. "
        f"Adjusted EBITDA {change(k.adjusted_ebitda_growth_pct)} year over year, from "
        f"{fmt(kpi.at[prior, 'adjusted_ebitda'])} in {prior} to {fmt(k.adjusted_ebitda)} in {year}. "
        f"Of {year} adjusted EBITDA, {fmt(k.accepted_adjustments)} ({k.adjustment_reliance_pct:.2f}%) "
        f"came from provisionally accepted add-backs. In {year}, management proposed "
        f"{fmt(diagnostics.proposed_adjustment)} in adjustments, equivalent to "
        f"{diagnostics.pct_of_reported_ebitda:.2f}% of reported EBITDA{reliance}. The non-recurring nature "
        f"of the provisional add-backs and their supporting documentation require further verification.{support} "
        f"After screening, {diagnostics.num_needs_review:.0f} adjustments for {year} totaling "
        f"{fmt(unresolved)} remain unresolved. Across {first}–{year}, recurring expenses accounted for "
        f"{recurring:.2f}% of proposed adjustment dollars. These were excluded from adjusted EBITDA under "
        "the screening methodology. Their inclusion would require evidence that they do not represent ongoing operating costs."
    )
    comparison = ("exceeding" if gap > 0 else "trailing") + f" revenue growth by {abs(gap):.2f} percentage points"
    if gap > 0:
        comparison += " and raising concerns about operating leverage and cost sustainability"
    elif gap == 0:
        comparison = "matching revenue growth"
    doc.add_paragraph(
        f"Northstar retained {c['customer_retention_pct']:.2f}% of its {prior} customers, losing "
        f"{c[f'lost_customers_{year}']} customers in {year}. Revenue from the prior-year customer cohort "
        f"{change(nrr - 100)}, corresponding to net revenue retention of {nrr:.2f}%, while overall revenue "
        f"{change(k.pct_change_rev)}. Meanwhile, year-end headcount {change(k.headcount_growth_pct)} "
        f"to {k.headcount:.0f} employees. Annualized year-end base payroll {change(k.pct_change_payroll)}, "
        f"{comparison}."
    )
    relation = "exceeded" if net > 0 else "was below"
    reconciliation = (f"{relation} management-reported EBITDA by a net {fmt(abs(net))}"
                      if net else "matched management-reported EBITDA in aggregate")
    doc.add_paragraph(
        f"GL-calculated EBITDA {reconciliation} from {first} through {year}. Absolute monthly differences "
        f"totaled {fmt(diff.abs().sum())}." + (" These discrepancies require further investigation before "
        "the two measures can be fully reconciled." if diff.abs().sum() else "")
    )


def create_scope_and_methodology(doc):
    section(doc, "Scope and Methodology")
    doc.add_paragraph(
        "I undertook this project to enhance my knowledge of Python and pandas while exploring my interest in "
        "transaction advisory. To simulate a financial due diligence engagement, I used ChatGPT to generate "
        "synthetic datasets and a project framework. I used Python to develop a reproducible analytical "
        "workflow. All data used in this project are synthetic, and Northstar is a fictional company."
    )
    doc.add_paragraph(
        "The analysis covers 2023–2025. I used five original datasets."
    )
    doc.add_paragraph(
        "general_ledger.csv records all transactions from 2023 through 2025.", "List Bullet"
    )
    doc.add_paragraph(
        "monthly_financials.csv contains monthly reported revenue, COGS, gross profit, operating expenses, "
        "and EBITDA.", "List Bullet"
    )
    doc.add_paragraph(
        "employees.csv includes department, base salary, employment status, and hire and termination dates.", "List Bullet"
    )
    doc.add_paragraph(
        "customers.csv includes industry, region, and credit terms.", "List Bullet"
    )
    doc.add_paragraph(
        "adjustments.csv contains management’s proposed EBITDA adjustments and supporting rationale.", "List Bullet"
    )
    doc.add_heading("Validation, reconciliation and adjustments", 2)
    doc.add_paragraph(
        "The synthetic datasets intentionally included data quality issues. Before cleaning, I identified "
        "duplicate transactions, checked for missing values, and reviewed customer and employee identifiers. "
        "Data preparation included removing duplicate GL entries, standardizing date formats and department "
        "labels (e.g., “It” to “IT”), and checking merge cardinality to reduce the risk of duplicate records "
        "during joins."
    )
    doc.add_paragraph(
        "After cleaning the data, I aggregated general ledger transactions by month and account "
        "classification, calculated financial performance measures, and compared them with "
        "management-reported monthly financials. I initially screened for absolute monthly differences "
        "greater than $5,000 in revenue, COGS, gross profit, operating expenses, or EBITDA. The automated "
        "findings module separately flagged absolute monthly EBITDA differences greater than $1,000. Neither "
        "threshold represents formal materiality. Signed and absolute differences were evaluated separately, "
        "and reconciliation discrepancies were not treated as automatic EBITDA add-backs."
    )
    doc.add_paragraph(
        "I then classified management’s proposed adjustments as “accepted,” “rejected,” or “needs review.” "
        "Items classified by management as non-recurring and outside the Travel & Entertainment category were "
        "provisionally accepted under a rules-based screening procedure. Recurring expenses were rejected "
        "because removing ongoing operating costs risks overstating sustainable earnings. Remaining "
        "adjustments were left for further review. These classifications were not independently "
        "substantiated. I evaluated adjustment intensity, recurrence, acceptance rates by count and dollars, "
        "and adjustment categories, and performed a sensitivity analysis using varying proportions of "
        "provisionally accepted adjustments."
    )
    section(doc, "Scope and Methodology (continued)")
    doc.add_heading("Revenue, profitability and customer retention", 2)
    doc.add_paragraph(
        "Revenue analysis used aggregated annual and monthly totals to evaluate growth rates, high and low "
        "revenue months, and significant month-to-month movements. EBITDA analysis included annual and "
        "monthly results, margins, and trailing twelve-month GL-calculated EBITDA. Management-reported EBITDA "
        "was used as the baseline for the adjusted EBITDA bridge."
    )
    doc.add_paragraph(
        "I classified customers as new, lost, or existing by comparing their revenue in 2024 and 2025. "
        "Existing customers were further classified as existing-growth, approximately flat, or "
        "existing-decline using separate medians for positive and negative revenue growth rates. Growth at or "
        "above the positive median qualified as existing-growth. Growth at or below the negative median "
        "qualified as existing-decline. Rates between these thresholds were approximately flat. I used the "
        "2024 revenue-generating customer cohort to calculate customer retention, net revenue retention "
        "(NRR), and gross revenue retention (GRR). NRR includes expansion revenue from retained customers, "
        "while GRR excludes it. Both measure annual customer revenue rather than contractual recurring "
        "revenue. I evaluated individual customer and industry concentration, distinguishing consolidated "
        "revenue from matched customer revenue where applicable. Gross margin analysis evaluated both "
        "consolidated and customer-level profitability."
    )
    doc.add_heading("Headcount and annualized payroll", 2)
    doc.add_paragraph(
        "I analyzed Northstar’s employee data to evaluate headcount, payroll, and labor efficiency. Unique "
        "employee IDs were used to distinguish employees who shared names. I counted employees hired on or "
        "before year-end whose termination date was blank or after that year-end. Payroll was estimated using "
        "annualized base salaries for employees active at year-end, rather than actual historical payroll "
        "expense. Historical salary changes were not independently available. Revenue per year-end employee "
        "was calculated as a workforce efficiency indicator rather than a direct measure of individual "
        "productivity."
    )
    doc.add_heading("Automated findings and scope limitations", 2)
    doc.add_paragraph(
        "Finally, I created an automated findings module containing 17 predefined screening rules. When a "
        "rule’s threshold or condition is met, the module generates a finding with its predetermined "
        "severity, category, financial impact, recommendation, and analytical source. These findings are "
        "indicators for further investigation rather than confirmed financial misstatements. Appendix A3 "
        "documents all 17 screening criteria."
    )
    doc.add_paragraph(
        "This project focuses on historical quality of earnings (QoE), revenue sustainability, customer "
        "concentration, workforce costs, and EBITDA normalization. Net working capital, debt and debt-like "
        "items, cash flow and cash conversion, tax due diligence, independent verification of management "
        "adjustments, valuation, and transaction pricing were outside its scope."
    )


def create_data_integrity_section(doc, r):
    section(doc, "Data integrity and reconciliation")
    v, c = r["validation"], r["cleaning"]
    m = r["reconciliation"]["merged_summary"]
    ex = m[m.ebitda_diff.ne(0)]
    doc.add_paragraph(f"The ledger covers {v['earliest_formatted']} through {v['latest_formatted']}. "
                      f"The reconciliation matched {len(m)} monthly periods from {m.period.min()} to {m.period.max()}.")
    sources = {"gl":"General ledger", "mf":"Monthly financials", "cs":"Customers",
               "emp":"Employees", "adj":"Adjustments"}
    table(doc, "Table 1   /   Source inventory before cleaning", ["Dataset", "Rows", "Columns"],
          [[name, f"{len(v[key]):,}", len(v[key].columns)] for key, name in sources.items()])
    doc.add_heading("Ledger preparation", 2)
    doc.add_paragraph(
        f"Removing {len(c['duplicate_transactions'])} exact duplicates left {len(c['gl_clean']):,} entries. "
        f"The raw ledger had {v['gl'].account_name.isna().sum()} missing account names and "
        f"{v['gl'].department.isna().sum()} blank departments. The cleaning rules assigned "
        f"{len(c['inferred_departments'])} departments based on account category "
        f"(Sales for revenue and Operations for COGS). {len(c['requires_investigation'])} remain open.")
    doc.add_paragraph("The pipeline parsed dates, trimmed vendor and customer fields, standardized customer IDs "
                      "and department names, and aligned adjustment labels. The workbook lists excluded and unresolved rows.")
    table(doc, "Table 2   /   Monthly EBITDA exceptions in USD",
          ["Period", "Management", "GL", "GL less reported"],
          [[x.period, fmt(x.reported_ebitda), fmt(x.calculated_ebitda), fmt(x.ebitda_diff)]
           for x in ex.itertuples()], [1,1.3,1.3,1.4])
    doc.add_heading("Difference across all months", 2)
    doc.add_paragraph(f"GL less reported EBITDA totaled {fmt(m.ebitda_diff.sum())} net and "
                      f"{fmt(m.ebitda_diff.abs().sum())} in absolute differences. Net differences were "
                      f"{fmt(m.rev_diff.sum())} for revenue, {fmt(m.cogs_diff.sum())} for cost of goods sold "
                      f"and {fmt(m.opex_diff.sum())} for operating expenses.")
    doc.add_paragraph("These differences require reconciliation to source records. They do not enter the "
                      "add-back bridge. The comparison provides no independent verification.")


def create_financial_overview(doc, r, folder):
    section(doc, "Financial performance")
    k = r["scorecard"]["kpi_summary"].set_index("year").copy()
    k["cogs"] = r["gross_margin"]["gma_yr"].rename(index=int).cogs
    k.loc[k.index[0], "pct_change_rev"] = None
    m = r["ebitda"]["monthly_ebitda"].set_index("period")
    low = m.ebitda.idxmin()
    peak = r["revenue"]["month_growth"].nlargest(1, "revenue").iloc[0]
    doc.add_paragraph(f"GL sales rose from {fmt(k.revenue.iloc[0],'m')} to {fmt(k.revenue.iloc[-1],'m')}. "
                      f"Monthly revenue peaked at {fmt(peak.revenue)} in {peak.month}. "
                      f"The lowest monthly GL EBITDA was {fmt(m.at[low,'ebitda'])} in {low}.")
    annual(doc, "Table 3   /   Consolidated performance in USD", k, [
        ("GL revenue","revenue","usd"), ("Revenue growth","pct_change_rev","pct"),
        ("Cost of goods sold","cogs","usd"), ("Gross profit","gross_profit","usd"),
        ("Gross margin","gross_margin_pct","pct"), ("Margin change","gross_margin_change_pp","pp"),
        ("Reported EBITDA","reported_ebitda","usd"), ("Reported margin","reported_ebitda_margin","pct")])
    chart(doc, folder, "monthly", "Figure 1   /   Monthly ledger results and trailing twelve months", [
        ("USD millions", m[["revenue"]].rename(columns={"revenue":"Monthly revenue"}) / 1e6),
        ("USD millions", m[["ebitda","TTM"]].rename(columns={"ebitda":"Monthly EBITDA","TTM":"Trailing EBITDA"}) / 1e6)])
    doc.add_paragraph(f"Trailing GL EBITDA starts after twelve months and ends at {fmt(m.TTM.iloc[-1])}. "
                      "Reported EBITDA comes from management. Both EBITDA margins in this report use GL revenue.")


def create_customer_analysis(doc, r):
    section(doc, "Customer retention and profitability")
    c, g = r["customers"], r["gross_margin"]
    s = r["scorecard"]
    a = s["customer_kpis"]
    movement = c["classification_summary"]
    doc.add_paragraph(
        f"Active customers increased from {a['active_customers_2024']} to {a['active_customers_2025']}. "
        f"Northstar retained {a['retained_customers_2025']} customers ({a['customer_retention_pct']:.2f}%). "
        f"Net revenue retention was {a['net_revenue_retention_pct']:.2f}% and gross retention, which excludes "
        f"expansion, was {a['gross_revenue_retention_pct']:.2f}%. These measures track annual sales, not contracts.")
    table(doc, "Table 4   /   Matched accounts by sales movement",
          ["Classification","Count","2024","2025","Change"],
          [[name, int(x.customer_count), fmt(x.revenue_2024), fmt(x.revenue_2025), fmt(x.revenue_change)]
           for name,x in movement.iterrows()], [1.5,.55,1.35,1.35,1.35])
    matched = c["rev_25"]["2025_revenue"].sum()
    gl = s["kpi_summary"].set_index("year").at[2025,"revenue"]
    ind = s["industry_concentration_pct"].sort_values("2025", ascending=False)
    doc.add_heading("Concentration and gross profit", 2)
    doc.add_paragraph(f"Shares use {fmt(matched)} of matched 2025 revenue. Consolidated GL sales were "
                      f"{fmt(gl)}, a difference of {fmt(gl-matched)}. {ind.index[0]} was the largest industry "
                      f"at {ind.iloc[0]['2025']:.2f}% versus {ind.iloc[0]['2024']:.2f}% in 2024.")
    profit = g["gma_customer_yr"].rename_axis(["customer_id","year"]).reset_index()
    top = c["rev_25"].nlargest(5,"2025_revenue").merge(
        profit[profit.year.astype(str).eq("2025")], on="customer_id", validate="one_to_one")
    table(doc, "Table 5   /   Largest 2025 accounts by matched sales",
          ["Account","Sales","Share","Gross profit","Margin"],
          [[x.customer_id, fmt(x.revenue), fmt(x.concentration_pct,"pct"), fmt(x.gross_profit),
            fmt(x.gross_margin_pct,"pct")] for x in top.itertuples()], [1,1.45,.85,1.35,.9])
    all_sales = g["gma_cs_avg"]
    flags = all_sales[(all_sales.revenue >= g["high_rev_threshold"]) &
                      (all_sales.gross_margin_pct <= g["low_gm_threshold"])]
    doc.add_heading("Three-year customer screen", 2)
    doc.add_paragraph(f"{len(flags)} accounts met both cutoffs across 2023 through 2025, with total sales at or above "
                      f"{fmt(g['high_rev_threshold'])} and gross margin at or below {g['low_gm_threshold']:.2f}%. "
                      + " ".join(f"{i} recorded {fmt(x.revenue)} at {x.gross_margin_pct:.2f}%."
                                 for i,x in flags.iterrows()))


def create_qoe_analysis(doc, r, folder):
    section(doc, "Quality of earnings")
    q = r["qoe_adjustments"]["adjusted_ebitda"].copy()
    d = r["adjustment_quality"]["adjustment_diagnostics"]
    k = r["scorecard"]["kpi_summary"].set_index("year")
    bridge = q.join(d.proposed_adjustment).join(k[["adjustment_reliance_pct","reported_ebitda_growth_pct",
                                                  "adjusted_ebitda_growth_pct"]])
    doc.add_paragraph("The bridge adds only provisionally accepted items to management EBITDA. "
                      "GL figures provide a separate comparison. Review and rejected amounts are excluded. "
                      "No independent review has substantiated the add-backs. Adjusted EBITDA remains an estimate.")
    annual(doc, "Table 6   /   Annual EBITDA bridge and comparison in USD", bridge, [
        ("GL EBITDA","calculated_ebitda","usd"), ("GL less reported","ebitda_diff","usd"),
        ("Management proposals","proposed_adjustment","usd"), ("Needs review","Needs Review","usd"),
        ("Rejected","Rejected","usd"), ("Reported EBITDA","reported_ebitda","usd"),
        ("Plus provisional items","accepted_adjustments","usd"), ("Adjusted EBITDA","adjusted_ebitda","usd"),
        ("Reported growth","reported_ebitda_growth_pct","pct"), ("Adjusted growth","adjusted_ebitda_growth_pct","pct"),
        ("EBITDA uplift","ebitda_uplift_pct","pct"), ("Reported margin","reported_ebitda_margin","pct"),
        ("Adjusted margin","adjusted_ebitda_margin","pct"), ("Margin uplift","margin_uplift_pp","pp"),
        ("Add-backs / adjusted EBITDA","adjustment_reliance_pct","pct")])
    comparison = q[["reported_ebitda","adjusted_ebitda"]].copy() / 1e6
    comparison.columns = ["Reported", "Adjusted"]
    chart(doc, folder, "earnings", "Figure 2   /   Reported and adjusted EBITDA",
          [("USD millions", comparison)], True)
    doc.add_paragraph(f"In {q.index[-1]}, provisional items increased the margin by "
                      f"{q.margin_uplift_pp.iloc[-1]:.2f} percentage points. They represented "
                      f"{bridge.adjustment_reliance_pct.iloc[-1]:.2f}% of adjusted EBITDA.")


def create_adjustment_analysis(doc, r):
    section(doc, "Adjustment quality")
    a = r["adjustment_quality"]
    d = a["adjustment_diagnostics"]
    largest = a["adj_mix_cat"].nlargest(1,"amount")
    doc.add_paragraph("The screen provisionally accepts non-recurring expenses outside Travel & Entertainment, "
                      "rejects recurring expenses and leaves other proposals open. "
                      f"{largest.index[0]} led proposed dollars at {fmt(largest.amount.iloc[0])} across all years.")
    annual(doc, "Table 7   /   Management proposals and provisional acceptance", d, [
        ("Proposed","proposed_adjustment","usd"), ("Growth","proposed_adjustment_growth_pct","pct"),
        ("Share of reported EBITDA","pct_of_reported_ebitda","pct"),
        ("Accepted by count","acceptance_rate_count","pct"), ("Accepted by value","acceptance_rate_dollars","pct"),
        ("Open items","num_needs_review","n")])
    table(doc, "Table 8   /   Management recurrence labels across all years",
          ["Label","Count","Amount","Share"],
          [[i,int(x["count"]),fmt(x.amount),fmt(x.concentration_pct,"pct")] for i,x in a["adj_mix_ind"].iterrows()],
          [1.55,.7,1.4,.8])
    repeated = a["recurring_adjustments"]
    doc.add_heading("Repeated descriptions and open proposals", 2)
    doc.add_paragraph(f"{len(repeated)} descriptions appear in the recurring expense schedule. "
                      + " ".join(f"{name.split(':')[0]} appeared {int(x['count'])} times "
                                 f"({fmt(x.amount)})." for name,x in repeated.iterrows()))
    unresolved = a["adj_qual"].query("needs_review == 1")
    doc.add_paragraph(f"Across all years, {len(unresolved)} open proposals total {fmt(unresolved.amount.sum())}. "
                      "The workbook lists management’s rationale for each.")
    annual(doc, "Table 9   /   EBITDA by share of provisional dollars retained", a["ebitda_sensitivity"],
           [(f"{rate}% retained", f"accept_{rate}_pct","usd") for rate in (0,25,50,75,100)])
    doc.add_paragraph("These scenarios vary only the share of provisional items included. They assign no probability "
                      "to recovery and leave open proposals outside earnings.")


def create_payroll_analysis(doc, r, folder):
    section(doc, "Headcount and payroll")
    p = r["payroll"]
    frame = p["salary_rev_growth"].set_index("year").join(
        p["headcount_movements"].set_index("year")[["hires","terminations"]])
    doc.add_paragraph("Annualized payroll sums base salaries for employees on staff at year-end. "
                      "It excludes bonuses and does not measure actual expense incurred during the year. "
                      "Revenue per year-end employee is a staffing ratio, not individual productivity.")
    annual(doc, "Table 10   /   Workforce and annualized base salaries", frame, [
        ("Hires","hires","n"), ("Terminations","terminations","n"), ("Ending headcount","headcount","n"),
        ("Headcount growth","headcount_growth_pct","pct"), ("Annualized base pay","total_payroll","usd"),
        ("Average salary","avg_salary","usd"), ("Revenue per employee","revenue_per_employee","usd"),
        ("Base pay / GL revenue","annualized_payroll_pct_of_revenue","pct")])
    growth = frame[["pct_change_rev","pct_change_payroll"]].iloc[1:].copy()
    growth.columns = ["GL revenue", "Annualized payroll"]
    chart(doc, folder, "staffing", "Figure 3   /   Year-over-year growth", [("Percent",growth)], True)
    dept = p["department_payroll"]
    years = list(frame.index)
    table(doc,"Table 11   /   Department headcount and annualized pay in USD millions",
          ["Department", *[f"{y} staff / pay" for y in years]],
          [[name, *[f"{x.headcount}  /  {fmt(x.annualized_payroll,'m')}" for x in block.sort_values("year").itertuples()]]
           for name,block in dept.groupby("department")], [1.1,1,1,1])
    last = frame.iloc[-1]
    summary = doc.add_paragraph(f"Annualized pay grew {last.pct_change_payroll:.2f}% against revenue growth of "
                      f"{last.pct_change_rev:.2f}%, a gap of {last.payroll_rev_growth_gap_pp:.2f} percentage points.")
    summary.paragraph_format.space_before = Pt(6)


def create_findings_summary(doc, r):
    section(doc, "Key due diligence findings")
    f = r["findings"]
    df = f["findings_df"]
    counts = ", ".join(f"{n} {i.lower()}" for i,n in f["findings_by_severity"].items())
    doc.add_paragraph(f"Custom thresholds flagged {len(df)} items ({counts}). These preliminary screens do not "
                      "establish misstatement. Several flags concern the same dollars, so impacts cannot be added.")
    tab = pd.crosstab(df.category, df.severity).reindex(index=f["findings_by_category"].index, columns=f["findings_by_severity"].index, fill_value=0)
    table(doc, "Table 12   /   Screening results by severity", ["Category",*tab.columns],
          [[i,*row] for i,row in tab.iterrows()], [1.9,.65,.9,.65,1.3])
    doc.add_heading("High severity   /   Impact and follow-up", 2)
    for x in df[df.severity.eq("High")].itertuples():
        p = doc.add_paragraph()
        p.paragraph_format.keep_together = True
        p.paragraph_format.line_spacing = 1
        p.add_run(f"{x.finding_id}  •  {x.category}    ").bold = True
        p.add_run(f"{x.financial_impact} {x.recommendation}")
    doc.add_heading("Medium severity", 2)
    medium = df[df.severity.eq("Medium")]
    doc.add_paragraph("The CSV includes full observations and follow-up. "
                      + "Medium flags by category include " +
                      ", ".join(f"{i} ({n})" for i,n in medium.category.value_counts().items()) + ".")


def create_conclusion(doc, r):
    section(doc, "Conclusion")
    k = r["scorecard"]["kpi_summary"].sort_values("year").iloc[-1]
    year = int(k.year)
    scenarios = r["adjustment_quality"]["ebitda_sensitivity"].loc[year]
    c = r["scorecard"]["customer_kpis"]
    grr, nrr = c["gross_revenue_retention_pct"], c["net_revenue_retention_pct"]
    differences = r["reconciliation"]["merged_summary"]
    largest = differences.loc[differences.ebitda_diff.abs().idxmax()]
    month = pd.to_datetime(largest.period).strftime("%B %Y")
    trend = ("the earnings decline" if k.reported_ebitda_growth_pct < 0 else "the change in earnings")
    contrast = ("divergence" if k.reported_ebitda_growth_pct < 0 < k.adjusted_ebitda_growth_pct else "difference")
    dependency = "heavily " if k.adjustment_reliance_pct > 30 else ""
    doc.add_paragraph(
        f"The sustainability of Northstar’s earnings remains uncertain. In {year}, GL revenue "
        f"{change(k.pct_change_rev)}, while management-reported EBITDA {change(k.reported_ebitda_growth_pct)}. "
        f"Operating expenses such as consulting fees, legal fees, and the owner’s personal travel warrant "
        f"further investigation, but their contribution to {trend} has not been established. The {contrast} "
        f"between reported and adjusted EBITDA raises questions about whether historical reported earnings "
        f"reflect sustainable operating performance. Northstar’s adjusted EBITDA is {dependency}dependent on "
        f"provisionally accepted add-backs that require further substantiation. The {year} sensitivity analysis "
        f"shows EBITDA of approximately ${scenarios.accept_0_pct:,.0f} without add-backs, "
        f"${scenarios.accept_50_pct:,.0f} with 50% of provisionally accepted adjustments, and "
        f"${scenarios.accept_100_pct:,.0f} with all provisionally accepted adjustments. The 50% scenario "
        "illustrates sensitivity to adjustment acceptance. It is not an independently supported estimate of normalized earnings."
    )
    retention = (" indicate that expansion revenue from retained customers partially offset customer losses "
                 "and contraction, but the existing customer cohort still generated less revenue than in the prior year."
                 if grr < nrr < 100 else " measure the same prior-year cohort before and after customer expansion.")
    workforce = ("Workforce expansion is another area of concern. Headcount growth outpaced revenue growth, and "
                 if k.headcount_growth_pct > k.pct_change_rev else "For the workforce, ")
    doc.add_paragraph(
        f"Operational sustainability is mixed. Gross revenue retention of {grr:.2f}% and net revenue retention "
        f"of {nrr:.2f}%{retention} {workforce}annualized year-end base payroll represented "
        f"{k.annualized_payroll_pct_of_revenue:.2f}% of annual GL revenue. Continued workforce expansion "
        "without corresponding revenue growth could place further pressure on operating margins."
    )
    exception = (f", including the unresolved {fmt(abs(largest.ebitda_diff))} difference in {month},"
                 if largest.ebitda_diff else "")
    doc.add_paragraph(
        "Further diligence should prioritize obtaining invoices, contracts, and prior-year expense histories "
        "to substantiate proposed add-backs. Other priorities include reconciling GL-calculated and "
        f"management-reported EBITDA{exception} and investigating customer revenue trends and workforce costs. "
        "Until these matters are addressed, the sustainability of Northstar’s adjusted earnings remains uncertain, "
        "and the calculated adjusted EBITDA should not be treated as independently verified normalized earnings."
    )


def create_appendix(doc, r):
    section(doc, "Appendix   /   Supporting schedules")
    a = r["adjustment_quality"]
    table(doc, "A1   /   Largest proposals across all years", ["ID","Year","Description","Amount","Screen"],
          [[x.adjustment_id,x.year,x.description.split(":")[0],fmt(x.amount),x.analyst_classification]
           for x in a["largest_adjustments"].itertuples()], [1,.65,2.1,1.35,1.35])
    doc.add_paragraph("Accepted denotes provisional treatment throughout the schedules.")
    ind = r["scorecard"]["industry_concentration_pct"].sort_values("2025",ascending=False)
    table(doc,"A2   /   Share of matched sales by industry", ["Industry",*ind.columns],
          [[i, *[fmt(v,"pct") for v in row]] for i,row in ind.iterrows()])
    doc.add_heading("How to trace the report", 2)
    doc.add_paragraph("Northstar_FDD_Scorecard.xlsx contains the underlying schedules. Filter Reconciliation "
                      "by period to compare each statement line. Monthly GL includes trailing EBITDA. "
                      "Customer margins uses account and year as the combined key.")
    doc.add_paragraph("Use adjustment ID to trace items from Largest proposals or Open proposals to Adjustments. "
                      "Use finding ID to locate the corresponding record in Northstar_Automated_Findings.csv.")
    doc.add_paragraph("USD amounts in parentheses are negative. A dash indicates unavailable data. "
                      "Percentage-point changes compare rates directly. Growth for the opening period is unavailable.")


# Mirrors automated_findings.generate_findings, including rules without current hits.
SCREENING_RULES = [
    ("F001", "Revenue deterioration", "Annual revenue growth < 0%", "High", "Revenue trends / KPI summary"),
    ("F002", "Customer retention risk", "Annual customer retention < 95%", "Medium", "KPI summary"),
    ("F003", "Existing customer contraction", "Net revenue retention < 100%", "Medium", "KPI summary"),
    ("F004", "Customer revenue erosion", "Gross revenue retention < 95%", "Medium", "KPI summary"),
    ("F005", "Industry concentration", "Industry share of annual matched customer revenue > 20%", "Medium", "Customer analysis"),
    ("F006", "Individual concentration", "Customer share of annual consolidated GL revenue > 10%", "High", "Customer analysis / KPI summary"),
    ("F007", "Gross margin compression", "Annual gross margin change ≤ −1 pp", "Medium", "Gross margin analysis"),
    ("F008", "EBITDA deterioration", "Reported EBITDA growth ≤ −20%", "High", "KPI summary"),
    ("F009", "Divergent earnings trends", "Reported EBITDA growth < 0% and adjusted EBITDA growth > 0%", "High", "KPI summary"),
    ("F010", "Reconciliation discrepancy", "Absolute monthly difference between GL and reported EBITDA > $1,000", "Medium", "GL reconciliation"),
    ("F011", "Adjustment intensity", "Annual proposals as a share of reported EBITDA > 100%", "High", "Adjustment quality"),
    ("F012", "Add-back reliance", "Provisionally accepted items > 30% of adjusted EBITDA", "High", "KPI summary"),
    ("F013", "Recurring add-backs", "Recurring expenses > 20% of all proposed dollars across all years", "High", "Adjustment quality"),
    ("F014", "Unresolved proposals", "Needs-review items > 20% of all proposed dollars across all years", "Medium", "Adjustment quality"),
    ("F015", "Excess payroll growth", "Annualized payroll growth less revenue growth > 5 pp", "High", "KPI summary"),
    ("F016", "Labor efficiency deterioration", "Growth in revenue per year-end employee ≤ −10%", "Medium", "KPI summary"),
    ("F017", "Excess headcount growth", "Headcount growth less revenue growth > 10 pp", "Medium", "KPI summary"),
]


def create_screening_criteria(doc):
    section(doc, "Automated Due Diligence Screening Criteria")
    doc.add_paragraph("Growth rates compare consecutive years. Customer retention uses the prior-year cohort. "
                      "Concentration is tested for 2024 and 2025. Changes in rates use percentage points (pp).")
    headers = ["Rule ID", "Risk Indicator", "Trigger Condition", "Severity", "Analytical Source"]
    widths = [.68, 1.43, 2.64, .85, 1.35]
    table(doc, "A3   /   Revenue, customers and profitability", headers,
          SCREENING_RULES[:9], widths, left_align=True)
    section(doc, "Screening criteria (continued)")
    table(doc, "A3   /   Reconciliation, adjustments and workforce", headers,
          SCREENING_RULES[9:], widths, left_align=True)
    doc.add_heading("Interpreting the screening results", 2)
    doc.add_paragraph("These custom criteria apply to this simulated engagement. They do not represent "
                      "standard financial due diligence or audit materiality thresholds. Severity levels reflect "
                      "predetermined analytical judgments. A trigger warrants further investigation and does not "
                      "confirm a misstatement. An untriggered rule does not establish the absence of financial risk.")


def excel_format(key):
    """Keep source percentage values in percentage units using literal percent signs."""
    key = str(key).lower()
    if key.endswith("_pp"):
        return '+0.00" pp";-0.00" pp";0.00" pp"'
    if not key.startswith("accept_") and ("pct" in key or "margin" in key or key.startswith("acceptance_rate")):
        return '0.00"%"'
    if key in ("year","count","headcount","credit_terms_days","hires","terminations","net_hires",
               "ending_headcount","years_present","customer_count","total_adjustments","accepted",
               "rejected_flag","needs_review","rejected_indicator") or key.startswith("num_"):
        return "0"
    return '"$"#,##0.00;("$"#,##0.00);"$"0.00'


def export_schedules(r, folder):
    s, c, a = r["scorecard"], r["customers"], r["adjustment_quality"]
    g, p, clean = r["gross_margin"], r["payroll"], r["cleaning"]
    findings = r["findings"]["findings_df"]
    findings.to_csv(folder / "Northstar_Automated_Findings.csv", index=False, encoding="utf-8-sig")
    kpi = s["kpi_summary"].copy()
    kpi.loc[kpi.index[0],"pct_change_rev"] = None
    kpi = kpi.rename(columns={"total_payroll":"annualized_base_pay","revenue":"gl_revenue"})
    industries = s["industry_concentration_pct"].add_suffix("_pct")
    adjustments = r["qoe_adjustments"]["adj_clean"]
    payroll = p["salary_rev_growth"].copy()
    payroll.loc[payroll.index[0],["pct_change_rev","rev_growth"]] = None
    frames = {
        "Annual KPIs": kpi, "EBITDA bridge": r["qoe_adjustments"]["adjusted_ebitda"],
        "Diagnostics": a["adjustment_diagnostics"], "Sensitivity": a["ebitda_sensitivity"],
        "Adjustments": adjustments, "Open proposals": adjustments.query("analyst_classification == 'Needs Review'"),
        "Largest proposals": a["largest_adjustments"], "Categories": a["adj_mix_cat"],
        "Categories by year": a["adj_mix_cat_yr"], "Recurrence": a["adj_mix_ind"],
        "Repeated descriptions": a["recurring_adjustments"], "Classifications": a["classification_comparison"],
        "Reconciliation": r["reconciliation"]["merged_summary"], "Monthly GL": r["ebitda"]["monthly_ebitda"],
        "Monthly gross profit": g["gma_month"], "Customer KPIs": pd.DataFrame([s["customer_kpis"]]),
        "Movement": c["classification_summary"], "Accounts": c["cs_classify"].drop(columns="month"),
        "2024 shares": c["rev_24"], "2025 shares": c["rev_25"], "Industry shares": industries,
        "Customer margins": g["gma_customer_yr"], "Combined margins": g["gma_cs_avg"],
        "Annualized payroll": payroll, "Headcount": p["headcount_movements"],
        "Departments": p["department_payroll"], "Duplicates": clean["duplicate_transactions"],
        "Inferred departments": clean["inferred_departments"], "Missing departments": clean["requires_investigation"],
        "Findings": findings,
    }
    with pd.ExcelWriter(folder / "Northstar_FDD_Scorecard.xlsx", engine="openpyxl") as writer:
        for name, data in frames.items():
            frame = data.reset_index() if data.index.names[0] else data
            frame.to_excel(writer, sheet_name=name, index=False)
            ws = writer.sheets[name]
            ws.freeze_panes = "B2"
            ws.auto_filter.ref = ws.dimensions
            ws.sheet_view.showGridLines = False
            ws.sheet_properties.tabColor = TEAL
            ws.row_dimensions[1].height = 36
            for j, key in enumerate(frame.columns,1):
                width = min(60, max(19, len(str(key))+5, frame[key].astype(str).str.len().max()+3))
                ws.column_dimensions[get_column_letter(j)].width = width
                header = ws.cell(1,j)
                header.value = str(key).replace("_"," ")
                header.font = Font(name="Calibri", bold=True, color="FFFFFF")
                header.fill = PatternFill("solid", fgColor=NAVY)
                header.alignment = Alignment(wrap_text=True, vertical="center")
                for i in range(2,ws.max_row+1):
                    cell = ws.cell(i,j)
                    if i % 2 == 0:
                        cell.fill = PatternFill("solid", fgColor="EBF2F6")
                    if cell.data_type == "n":
                        cell.number_format = ("0" if str(key).startswith(("active_customers","lost_customers",
                                              "new_customers","retained_customers")) else excel_format(key))
                    if cell.is_date:
                        cell.number_format = "yyyy-mm-dd"
                    cell.alignment = Alignment(vertical="center", wrap_text=True)
                    if len(str(cell.value)) > width-4:
                        ws.row_dimensions[i].height = max(ws.row_dimensions[i].height or 15,
                                                         17 * (2 + len(str(cell.value)) // int(width-5)))


def export_text(doc, path):
    """Write an editable Notepad companion in document order."""
    lines = []
    for block in doc.iter_inner_content():
        if isinstance(block, Table):
            rows = [[cell.text for cell in row.cells] for row in block.rows]
            widths = [max(map(len, column)) for column in zip(*rows)]
            for row in rows:
                lines.append("  ".join(value.ljust(width) for value, width in zip(row, widths)))
            lines.append("")
        elif block.text:
            prefix = "- " if block.style.name == "List Bullet" else ""
            lines.extend([prefix + block.text, ""])
    path.write_text("\n".join(lines), encoding="utf-8-sig")


def create_final_qoe_report(results, output_dir):
    """Export the report and companion schedules without changing analysis frames."""
    folder = Path(output_dir)
    exhibits = folder / "exhibits"
    exhibits.mkdir(parents=True, exist_ok=True)
    path = folder / "Northstar_QoE_Report.docx"
    # Preserve existing documents, including the author's edits after a first run.
    if path.exists() or path.with_suffix(".txt").exists():
        i = 2
        while any((folder / f"Northstar_QoE_Report_{i}.{ext}").exists() for ext in ("docx", "txt")):
            i += 1
        path = folder / f"Northstar_QoE_Report_{i}.docx"
    doc = Document()
    configure(doc)
    create_title_page(doc, results)
    create_executive_summary(doc, results)
    create_scope_and_methodology(doc)
    create_data_integrity_section(doc, results)
    create_financial_overview(doc, results, exhibits)
    create_customer_analysis(doc, results)
    create_qoe_analysis(doc, results, exhibits)
    create_adjustment_analysis(doc, results)
    create_payroll_analysis(doc, results, exhibits)
    create_findings_summary(doc, results)
    create_conclusion(doc, results)
    create_appendix(doc, results)
    create_screening_criteria(doc)
    export_schedules(results, folder)
    doc.save(path)
    export_text(doc, path.with_suffix(".txt"))
    return path

