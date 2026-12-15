"""Clean and standardize the source tables."""

import pandas as pd


def clean_data(gl, cs, emp, adj):
    """Clean and standardize the source tables."""
    # General Ledger
    # At the start of the General Ledger section
    duplicate_mask = gl.duplicated()
    duplicate_transactions = gl.loc[duplicate_mask].copy()
    gl_clean = gl.loc[~duplicate_mask].copy()
    gl_clean["transaction_date"] = pd.to_datetime(gl_clean["transaction_date"], format="%Y-%m-%d")
    gl_clean["department"] = gl_clean["department"].str.title()
    gl_clean["department"] = gl_clean["department"].replace({"It":"IT", "Hr":"HR"})
    gl_clean["vendor_name"] = gl_clean["vendor_name"].str.strip()
    gl_clean["customer_id"] = gl_clean["customer_id"].str.strip().str.upper()
    gl_clean["account_name"] = (
        gl_clean["account_name"].str.strip()
        .replace({"T&E": "Travel & Entertainment"})
    )
    # Requiring Further Investigation
    missing_department = gl_clean["department"].isna()
    revenue_fill = missing_department & gl_clean["account_category"].eq("Revenue")
    cogs_fill = missing_department & gl_clean["account_category"].eq("COGS")

    gl_clean.loc[revenue_fill, "department"] = "Sales"
    gl_clean.loc[cogs_fill, "department"] = "Operations"

    inferred_departments = gl_clean.loc[revenue_fill | cogs_fill].copy()
    requires_investigation = gl_clean.loc[gl_clean["department"].isna()].copy()



    # Customers
    cs_clean = cs.copy()
    cs_clean["customer_since"] = pd.to_datetime(cs_clean["customer_since"], format="%Y-%m-%d")
    cs_clean["region"] = cs_clean["region"].str.strip().str.title()
    cs_clean["customer_name"] = cs_clean["customer_name"].str.strip()

    # Employees
    emp_clean = emp.copy()
    emp_clean["hire_date"] = pd.to_datetime(emp_clean["hire_date"], format="%Y-%m-%d")
    emp_clean["termination_date"] = pd.to_datetime(emp_clean["termination_date"], format="%Y-%m-%d")
    emp_clean["department"] = emp_clean["department"].str.title()
    emp_clean["department"] = emp_clean["department"].replace({"It":"IT", "Hr":"HR"})
    emp_clean["employment_status"] = emp_clean["employment_status"].str.strip().str.title()

    # Adjustments
    adj_clean = adj.copy()
    adj_clean["management_classification"] = adj_clean["management_classification"].str.strip().str.upper()
    adj_clean["category"] = adj_clean["category"].replace({"legal": "Legal"})

    return {
        "gl_clean": gl_clean,
        "cs_clean": cs_clean,
        "emp_clean": emp_clean,
        "adj_clean": adj_clean,
        "requires_investigation": requires_investigation,
        "duplicate_transactions": duplicate_transactions,
        "inferred_departments": inferred_departments,
    }

