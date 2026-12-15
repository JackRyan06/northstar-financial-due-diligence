"""Import and initial data review."""

import pandas as pd

def load_data(data_dir):
    """Import and initial data review."""
    # Import Files
    # General Ledger
    gl = pd.read_csv(data_dir / "general_ledger.csv")
    gl["transaction_date"] = pd.to_datetime(gl["transaction_date"], format='mixed')
    gl["transaction_date"] = gl["transaction_date"].dt.strftime('%Y-%m-%d')
    earliest_transaction = gl["transaction_date"].min()
    earliest_formatted = pd.to_datetime(earliest_transaction).strftime("%m/%d/%Y")
    latest_transaction = gl["transaction_date"].max()
    latest_formatted = pd.to_datetime(latest_transaction).strftime("%m/%d/%Y")

    # Customer Data & Employee
    cs = pd.read_csv(data_dir / "customers.csv")
    cs["customer_since"] = pd.to_datetime(cs["customer_since"], format='%Y-%m-%d')
    emp = pd.read_csv(data_dir / "employees.csv")
    current_employees = emp[(emp["employment_status"] == "Active") | (emp["employment_status"] == "active")]
    current_employees = current_employees["employee_id"].unique()

    # Monthly Financials and Adjustments
    mf = pd.read_csv(data_dir / "monthly_financials.csv")
    mf["period"] = pd.to_datetime(mf["period"]).dt.strftime('%Y-%m')
    adj = pd.read_csv(data_dir / "adjustments.csv")
    adj["date"] = pd.to_datetime(adj["date"], format="mixed")
    adj["date"] = adj["date"].dt.strftime('%Y-%m-%d')


    print("DATA VALIDATION \n"
          "--------------------------------------------\n"
          "General Ledger\n"
          f"Rows: {len(gl)}\n"
          f"Duplicate Entries: {gl.duplicated().sum()}\n"
          f"Missing Accounts: {gl["account_name"].isnull().sum()}\n"
          f"Missing Departments: {gl["department"].isnull().sum()}\n"
          f"Transaction Range: {earliest_formatted} - {latest_formatted}\n"
          "\n"
          "Customers\n"
          f"Customer Count: {len(cs["customer_name"].unique())}\n"
          f"Average Credit Terms Days: {cs["credit_terms_days"].mean()}\n"
          f"Largest Industry: {cs["industry"].value_counts().idxmax()}\n"
          "\n"
          "Adjustments\n"
          f"Largest Category: {str(adj["category"].value_counts().idxmax()).capitalize()}\n"
          f"Number of Recurring Adjustments: {(adj["recurrence_indicator"] == "Recurring").sum()}\n"
          f"Number of Non-Recurring Adjustments: {(adj["recurrence_indicator"] == "Non-recurring").sum()}\n"
          "\n"
          "Employees\n"
          f"Number of Active Employees: {len(current_employees)}\n"
          f"Largest Department: {str(emp["department"].value_counts().idxmax()).capitalize()}\n"
          f"Highest Paid Employee: {emp["employee_name"].iloc[emp["base_salary"].idxmax()]}\n"
          f"Lowest Paid Employee: {emp["employee_name"].iloc[emp["base_salary"].idxmin()]}"
    )

    return {
        "gl": gl,
        "cs": cs,
        "emp": emp,
        "mf": mf,
        "adj": adj,
        "earliest_formatted": earliest_formatted,
        "latest_formatted": latest_formatted,
        "current_employees": current_employees,
    }

