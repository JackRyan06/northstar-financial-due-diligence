# Northstar | Financial Due Diligence & Quality of Earnings

## Project Overview

Northstar is an independent financial due diligence (FDD) portfolio project that simulates a Quality of Earnings (QoE) engagement for a fictional distribution company. The project evaluates historical financial performance, earnings sustainability, customer concentration and retention, EBITDA adjustments, and workforce costs across fiscal years 2023–2025.

Using Python, I developed an end-to-end analytical pipeline that transforms raw financial and operational datasets into structured financial analyses, automated due diligence findings, supporting Excel schedules, and a professionally formatted Quality of Earnings report.

The project was designed to develop my Python and financial analysis skills while exploring my interest in financial due diligence, transaction advisory, and M&A analytics.

## Project Objectives

- Develop a reproducible financial due diligence workflow using Python.
- Validate, clean, and reconcile financial and operational datasets.
- Evaluate historical revenue, profitability, and earnings quality.
- Assess management-proposed EBITDA adjustments.
- Analyze customer retention, concentration, and profitability.
- Evaluate headcount expansion and annualized payroll costs.
- Automate the identification of potential financial and operational risks.
- Generate professional financial reporting deliverables directly from analytical outputs.

## Technologies Used

| Technology | Application |
|---|---|
| Python | Financial analysis and workflow automation |
| pandas | Data cleaning, transformation, aggregation, and financial calculations |
| Matplotlib | Financial data visualization |
| python-docx | Automated Word report generation |
| openpyxl | Excel supporting schedule generation and formatting |
| pathlib | Portable file and directory management |
| PyCharm | Development and debugging |

## Source Data

The analysis incorporates five synthetic datasets covering fiscal years 2023–2025.

| Dataset | Records | Description |
|---|---:|---|
| `general_ledger.csv` | 15,066 | Transaction-level financial records |
| `monthly_financials.csv` | 36 | Management-reported monthly financial statements |
| `customers.csv` | 150 | Customer characteristics and master data |
| `employees.csv` | 134 | Employee compensation and employment history |
| `adjustments.csv` | 52 | Management-proposed EBITDA adjustments |

The datasets intentionally contain inconsistencies and data quality issues to simulate challenges encountered during financial due diligence engagements.

## Analytical Workflow

```mermaid
flowchart TD
    A[Source Datasets] --> B[Data Validation]
    B --> C[Data Cleaning]
    C --> D[GL Reconciliation]
    D --> E[Revenue Analysis]
    D --> F[Customer Analysis]
    D --> G[Gross Margin Analysis]
    D --> H[EBITDA Analysis]
    D --> I[Quality of Earnings]
    C --> J[Headcount and Payroll Analysis]
    I --> K[Adjustment Quality and Sensitivity]
    E --> L[KPI Summary]
    F --> L
    G --> L
    H --> L
    K --> L
    J --> L
    L --> M[Automated Due Diligence Findings]
    M --> N[Report Generation]
    N --> O[QoE Report]
    N --> P[Excel Supporting Schedules]
    N --> Q[Findings Register and Charts]
```

## Key Analytical Components

### Data Validation and Financial Reconciliation

- Identifies duplicate transactions and missing data.
- Standardizes dates, department labels, and customer identifiers.
- Reconciles GL-calculated financial results against management-reported monthly financials.
- Quantifies signed and absolute financial reconciliation discrepancies.

### Revenue and Profitability Analysis

- Calculates monthly and annual revenue growth.
- Evaluates consolidated and customer-level gross margins.
- Analyzes monthly, annual, and trailing twelve-month EBITDA.
- Identifies revenue seasonality and profitability deterioration.

### Customer Analysis

- Classifies customers by revenue movement, including new, lost, growing, and declining customers.
- Calculates customer retention, net revenue retention (NRR), and gross revenue retention (GRR).
- Evaluates customer and industry concentration.
- Identifies high-revenue customers with comparatively weak gross margins.

### Quality of Earnings

- Applies a rules-based screening methodology to management-proposed EBITDA adjustments.
- Classifies adjustments as provisionally accepted, rejected, or requiring further review.
- Constructs annual reported-to-adjusted EBITDA bridges.
- Evaluates adjustment recurrence, acceptance rates, and reliance on add-backs.
- Performs sensitivity analysis using varying proportions of provisionally accepted adjustments.

### Headcount and Payroll Analysis

- Calculates historical year-end headcount using employee hire and termination dates.
- Evaluates annual hiring and termination activity.
- Estimates annualized year-end base payroll.
- Compares workforce expansion and payroll growth against revenue growth.
- Calculates revenue per year-end employee.

### Automated Due Diligence Findings

A rules-based findings module applies 17 predefined analytical screening criteria across financial and operational data.

Each triggered finding includes:

- Unique finding identifier.
- Risk category and severity.
- Applicable reporting period.
- Description of the finding.
- Financial impact.
- Recommended follow-up procedures.
- Supporting analytical source.

The screening criteria are documented in the appendix of the final QoE report.

## Selected Findings

The following results relate exclusively to the fictional Northstar case study.

| Metric | 2025 Result |
|---|---:|
| GL revenue | $25.50 million |
| Year-over-year revenue growth | 7.14% |
| Gross margin | 34.17% |
| Reported EBITDA growth | −63.37% |
| Reported EBITDA | $751,370 |
| Adjusted EBITDA | $2.61 million |
| Provisionally accepted add-backs / adjusted EBITDA | 71.27% |
| Customer retention | 92.59% |
| Net revenue retention | 93.44% |
| Gross revenue retention | 90.43% |
| Year-end headcount growth | 20.83% |
| Annualized payroll growth | 21.26% |
| Revenue per year-end employee growth | −11.34% |

The analysis identified a significant divergence between reported and adjusted earnings, substantial reliance on provisionally accepted EBITDA adjustments, contraction within the existing customer base, and workforce cost growth exceeding revenue growth.

The automated screening process generated **19 preliminary due diligence findings**, including six high-severity and thirteen medium-severity findings.

### Reported vs. Adjusted EBITDA

![Reported and Adjusted EBITDA](outputs/exhibits/earnings.png)

### Revenue and EBITDA Trends

![Monthly Revenue and EBITDA Trends](outputs/exhibits/monthly.png)

### Revenue vs. Annualized Payroll Growth

![Revenue and Annualized Payroll Growth](outputs/exhibits/staffing.png)

## Deliverables

The analytical pipeline generates the Word report, Excel supporting schedules, findings register, text report, and financial exhibits. A PDF version of the QoE report is also provided for convenient viewing.

| Deliverable | Description |
|---|---|
| [Quality of Earnings Report (PDF)](outputs/Northstar_QoE_Report.pdf) | 15-page financial due diligence report |
| [Quality of Earnings Report](outputs/Northstar_QoE_Report.docx) | 15-page financial due diligence report containing an executive summary, methodology, financial analysis, findings, conclusions, and supporting appendices |
| [Excel Supporting Schedules](outputs/Northstar_FDD_Scorecard.xlsx) | 30 worksheets containing detailed financial and operational analyses |
| [Automated Findings Register](outputs/Northstar_Automated_Findings.csv) | Structured register of preliminary due diligence findings |
| [Plain Text Report](outputs/Northstar_QoE_Report.txt) | Text-based version of the QoE report |
| [Financial Exhibits](outputs/exhibits/) | Programmatically generated financial charts |

The reporting module dynamically retrieves financial metrics from the analytical outputs rather than relying on manually entered financial results.

## Repository Structure

```text
northstar-financial-due-diligence/
├── README.md
├── .gitignore
├── requirements.txt
├── run_northstar.py
│
├── src/
│   ├── __init__.py
│   ├── adjustment_quality.py
│   ├── automated_findings.py
│   ├── customer_analysis.py
│   ├── data_cleaning.py
│   ├── data_validation.py
│   ├── ebitda_analysis.py
│   ├── final_qoe_report.py
│   ├── gl_reconciliation.py
│   ├── gross_margin_analysis.py
│   ├── headcount_payroll.py
│   ├── kpi_summary.py
│   ├── qoe_adjustments.py
│   └── revenue_trends.py
│
├── data/
│   ├── adjustments.csv
│   ├── customers.csv
│   ├── employees.csv
│   ├── general_ledger.csv
│   └── monthly_financials.csv
│
└── outputs/
    ├── Northstar_QoE_Report.pdf
    ├── Northstar_QoE_Report.docx
    ├── Northstar_QoE_Report.txt
    ├── Northstar_FDD_Scorecard.xlsx
    ├── Northstar_Automated_Findings.csv
    └── exhibits/
        ├── earnings.png
        ├── monthly.png
        └── staffing.png
```

| Directory | Purpose |
|---|---|
| `src/` | Financial analysis, data processing, automated findings, and report generation modules |
| `data/` | Original synthetic financial and operational datasets |
| `outputs/` | Financial due diligence reports and supporting analytical deliverables |
| `outputs/exhibits/` | Programmatically generated financial visualizations |

## Running the Project

### 1. Download the Repository

Clone or download the repository and navigate to the project directory.

### 2. Create a Virtual Environment

Python 3.12 or later is required for the source code syntax. Use a Python version compatible with the dependencies specified in `requirements.txt`.

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Execute the Analytical Pipeline

```bash
python run_northstar.py
```

The pipeline imports the source datasets, executes the financial and operational analyses, generates the automated findings, and creates the reporting deliverables in the `outputs` directory.

## Scope and Limitations

This project focuses on historical earnings quality, revenue sustainability, customer concentration, workforce costs, and EBITDA normalization.

The following areas are outside the scope of the project:

- Net working capital analysis.
- Debt and debt-like items.
- Cash flow and cash conversion analysis.
- Tax due diligence.
- Independent substantiation of management-proposed adjustments.
- Valuation and transaction pricing.

Provisionally accepted EBITDA adjustments represent preliminary rules-based classifications rather than independently verified normalization adjustments.

Annualized payroll represents base salaries for employees active at each year-end, rather than actual historical payroll expenses.

Automated findings represent custom analytical screening indicators and do not constitute confirmed financial misstatements or formal materiality assessments.

## Synthetic Data and AI Disclosure

Northstar Distribution Co. is fictional, and all financial and operational records used in this project are synthetic.

ChatGPT was used to generate the initial datasets and project framework and assist with code development, debugging, and report generation. I reviewed the analytical methodologies, financial outputs, and interpretations throughout the project.

This project is intended for educational and professional portfolio purposes. It does not represent an actual client engagement, audit, or investment recommendation.

## Author

**Jack Ryan**

Indiana University — Kelley School of Business

Accounting & Business Analytics

Independent Financial Due Diligence Portfolio Project
