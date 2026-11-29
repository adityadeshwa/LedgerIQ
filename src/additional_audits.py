from pathlib import Path
import random
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
RNG = np.random.default_rng(42)
random.seed(42)


def generate_extended_datasets(rows=1000):
    """Create reproducible demo data for GL, vendor, payment and payroll audits."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # ---------------- GENERAL LEDGER ----------------
    gl = []
    accounts = [
        ("1000", "Cash"), ("1100", "Accounts Receivable"),
        ("2000", "Accounts Payable"), ("3000", "Equity"),
        ("4000", "Revenue"), ("5000", "Operating Expense")
    ]
    for n in range(1, rows // 2 + 1):
        journal = f"JE-{n:05d}"
        amount = round(float(RNG.uniform(100, 25000)), 2)
        debit_acct, credit_acct = random.sample(accounts, 2)
        date = pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(RNG.integers(0, 300)))
        gl.extend([
            {"journal_id": journal, "line_number": 1, "entry_date": date, "account_code": debit_acct[0],
             "account_name": debit_acct[1], "debit": amount, "credit": 0.0, "reference": f"REF-{n:05d}"},
            {"journal_id": journal, "line_number": 2, "entry_date": date, "account_code": credit_acct[0],
             "account_name": credit_acct[1], "debit": 0.0, "credit": amount, "reference": f"REF-{n:05d}"}
        ])
    gl_df = pd.DataFrame(gl)
    for idx in [40, 120, 260]:
        if idx < len(gl_df):
            gl_df.loc[idx, "credit"] = 0.0
            gl_df.loc[idx, "debit"] = round(float(RNG.uniform(500, 5000)), 2)
    for idx in [80, 200]:
        if idx < len(gl_df):
            gl_df.loc[idx, "reference"] = ""
    gl_df.to_csv(DATA_DIR / "general_ledger.csv", index=False)

    # ---------------- VENDOR / PROCUREMENT ----------------
    vendors = []
    for n in range(1, rows + 1):
        vid = f"VEN-{n:05d}"
        vendors.append({
            "vendor_id": vid,
            "vendor_name": f"Vendor {n:04d}",
            "tax_id": f"TAX{n:08d}",
            "bank_account": f"ACCT{n:010d}",
             "onboarding_status": random.choices(["Approved", "Pending", "Rejected"], weights=[96, 3, 1])[0],
            "po_number": f"PO-{n:05d}",
            "po_amount": round(float(RNG.uniform(10000, 100000)), 2),
            "invoice_amount": 0.0,
            "contract_limit": 0.0,
            "payment_terms_days": random.choice([15, 30, 45, 60])
        })
    vendor_df = pd.DataFrame(vendors)
    vendor_df["contract_limit"] = (vendor_df["po_amount"] * 1.20).round(2)
    vendor_df["invoice_amount"] = (
        vendor_df["po_amount"] * RNG.uniform(0.30, 0.95, size=rows)
    ).round(2)
    # deliberate review scenarios
    if rows > 10:
        vendor_df.loc[10, "tax_id"] = vendor_df.loc[9, "tax_id"]
        vendor_df.loc[20, "bank_account"] = vendor_df.loc[19, "bank_account"]
        vendor_df.loc[30, "onboarding_status"] = "Pending"
        vendor_df.loc[40, "invoice_amount"] = vendor_df.loc[40, "po_amount"] + 25000
        vendor_df.loc[50, "invoice_amount"] = vendor_df.loc[50, "contract_limit"] + 15000
    vendor_df.to_csv(DATA_DIR / "vendor_procurement.csv", index=False)

    # ---------------- PAYMENTS ----------------
    payments = []
    for n in range(1, rows + 1):
        amount = round(float(RNG.uniform(500, 50000)), 2)
        payments.append({
            "payment_id": f"PAY-{n:05d}",
            "vendor_id": f"VEN-{n:05d}",
            "invoice_number": f"INV-{n:05d}",
            "payment_date": pd.Timestamp("2026-01-01") + pd.Timedelta(days=int(RNG.integers(0, 300))),
            "amount": amount,
            "payment_method": random.choice(["NEFT", "RTGS", "IMPS", "Cheque"]),
            "payment_status": random.choice(["Completed", "Pending", "Failed"]),
            "reference_number": f"UTR{n:012d}"
        })
    pay_df = pd.DataFrame(payments)
    if rows > 10:
        pay_df.loc[10, "payment_id"] = pay_df.loc[9, "payment_id"]
        pay_df.loc[20, "reference_number"] = ""
        pay_df.loc[30, "amount"] = -1500
        pay_df.loc[40, "invoice_number"] = "INV-NOT-FOUND"
    pay_df.to_csv(DATA_DIR / "payments.csv", index=False)

    # ---------------- PAYROLL ----------------
    payroll = []
    departments = ["Engineering", "Finance", "HR", "Sales", "Operations"]
    for n in range(1, rows + 1):
        salary = round(float(RNG.uniform(18000, 120000)), 2)
        overtime_hours = round(float(RNG.uniform(0, 25)), 1)
        overtime_rate = 300.0
        overtime_amount = round(overtime_hours * overtime_rate, 2)
        bonus = round(float(RNG.choice([0, 0, 0, 2000, 5000, 10000])), 2)
        gross = round(salary + overtime_amount + bonus, 2)
        deductions = round(gross * float(RNG.uniform(0.03, 0.15)), 2)
        payroll.append({
            "employee_id": f"EMP-{n:05d}",
            "employee_name": f"Employee {n:04d}",
            "department": random.choice(departments),
            "pay_period": "2026-10",
            "base_salary": salary,
            "overtime_hours": overtime_hours,
            "overtime_amount": overtime_amount,
            "bonus": bonus,
            "gross_pay": gross,
            "deductions": deductions,
            "net_pay": round(gross - deductions, 2),
            "bank_account": f"SAL{n:010d}",
            "employment_status": random.choices(["Active", "Inactive"], weights=[98, 2])[0]
        })
    payroll_df = pd.DataFrame(payroll)
    if rows > 10:
        payroll_df.loc[10, "employee_id"] = payroll_df.loc[9, "employee_id"]
        payroll_df.loc[20, "overtime_hours"] = 85
        payroll_df.loc[30, "net_pay"] += 5000
        payroll_df.loc[40, "employment_status"] = "Inactive"
        payroll_df.loc[50, "bank_account"] = payroll_df.loc[49, "bank_account"]
    payroll_df.to_csv(DATA_DIR / "payroll.csv", index=False)

    print("Extended audit datasets generated:")
    for filename in ["general_ledger.csv", "vendor_procurement.csv", "payments.csv", "payroll.csv"]:
        print(f"- {DATA_DIR / filename}")


def _flag(df, mask, reason):
    mask = pd.Series(mask, index=df.index).fillna(False).astype(bool)
    df.loc[mask, "is_flagged"] = 1
    df.loc[mask, "risk_reasons"] = df.loc[mask, "risk_reasons"].apply(
        lambda current: f"{current}; {reason}".strip("; ")
    )


def audit_general_ledger(df):
    out = df.copy()
    out["entry_date"] = pd.to_datetime(out["entry_date"], errors="coerce")
    for col in ["debit", "credit"]:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out["is_flagged"] = 0
    out["risk_reasons"] = ""
    _flag(out, out.duplicated(["journal_id", "line_number"], keep=False), "Duplicate Journal Line")
    _flag(out, out["debit"].isna() | out["credit"].isna() | (out["debit"] < 0) | (out["credit"] < 0), "Invalid Debit or Credit")
    _flag(out, (out["debit"] > 0) & (out["credit"] > 0), "Debit and Credit Both Populated")
    _flag(out, out["reference"].fillna("").astype(str).str.strip().eq(""), "Missing Reference")
    totals = out.groupby("journal_id").agg(debit_total=("debit", "sum"), credit_total=("credit", "sum"))
    unbalanced = totals.index[(totals["debit_total"] - totals["credit_total"]).abs() > 0.01]
    _flag(out, out["journal_id"].isin(unbalanced), "Unbalanced Journal")
    return out


def audit_vendor_procurement(df):
    out = df.copy()
    out["is_flagged"] = 0
    out["risk_reasons"] = ""
    _flag(out, out.duplicated(["tax_id"], keep=False), "Duplicate Vendor Tax ID")
    _flag(out, out.duplicated(["bank_account"], keep=False), "Shared Vendor Bank Account")
    _flag(out, out["onboarding_status"].ne("Approved"), "Vendor Not Approved")
    _flag(out, pd.to_numeric(out["invoice_amount"], errors="coerce") > pd.to_numeric(out["po_amount"], errors="coerce"), "Invoice Exceeds Purchase Order")
    _flag(out, pd.to_numeric(out["invoice_amount"], errors="coerce") > pd.to_numeric(out["contract_limit"], errors="coerce"), "Invoice Exceeds Contract Limit")
    _flag(out, out[["tax_id", "bank_account", "po_number"]].isna().any(axis=1), "Missing Vendor or Procurement Details")
    return out


def audit_payments(df):
    out = df.copy()
    out["payment_date"] = pd.to_datetime(out["payment_date"], errors="coerce")
    out["amount"] = pd.to_numeric(out["amount"], errors="coerce")
    out["is_flagged"] = 0
    out["risk_reasons"] = ""
    _flag(out, out.duplicated(["payment_id"], keep=False), "Duplicate Payment ID")
    _flag(out, out.duplicated(["reference_number"], keep=False) & out["reference_number"].fillna("").ne(""), "Duplicate Payment Reference")
    _flag(out, out["amount"].isna() | (out["amount"] <= 0), "Invalid Payment Amount")
    _flag(out, out["reference_number"].fillna("").astype(str).str.strip().eq(""), "Missing Payment Reference")
    _flag(out, out["payment_date"].isna(), "Invalid Payment Date")
    _flag(out, ~out["payment_status"].isin(["Completed", "Pending", "Failed"]), "Unknown Payment Status")
    return out


def audit_payroll(df):
    out = df.copy()
    numeric = ["base_salary", "overtime_hours", "overtime_amount", "bonus", "gross_pay", "deductions", "net_pay"]
    for col in numeric:
        out[col] = pd.to_numeric(out[col], errors="coerce")
    out["is_flagged"] = 0
    out["risk_reasons"] = ""
    _flag(out, out.duplicated(["employee_id", "pay_period"], keep=False), "Duplicate Payroll Record")
    _flag(out, out[numeric].isna().any(axis=1) | (out[numeric] < 0).any(axis=1), "Invalid Payroll Amount")
    expected_gross = out["base_salary"] + out["overtime_amount"] + out["bonus"]
    _flag(out, (out["gross_pay"] - expected_gross).abs() > 0.01, "Gross Pay Calculation Mismatch")
    expected_net = out["gross_pay"] - out["deductions"]
    _flag(out, (out["net_pay"] - expected_net).abs() > 0.01, "Net Pay Calculation Mismatch")
    _flag(out, out["overtime_hours"] > 60, "Unusually High Overtime")
    _flag(out, out["employment_status"].eq("Inactive"), "Payment to Inactive Employee")
    _flag(out, out.duplicated(["bank_account"], keep=False), "Shared Payroll Bank Account")
    return out


MODULE_CONFIG = {
    "General Ledger Audit": ("general_ledger.csv", audit_general_ledger, "journal_id"),
    "Vendor / Procurement Audit": ("vendor_procurement.csv", audit_vendor_procurement, "vendor_id"),
    "Payment Audit": ("payments.csv", audit_payments, "payment_id"),
    "Payroll Audit": ("payroll.csv", audit_payroll, "employee_id"),
}


def load_and_audit(module_name):
    if module_name not in MODULE_CONFIG:
        raise ValueError(f"Unsupported module: {module_name}")
    filename, audit_function, _ = MODULE_CONFIG[module_name]
    path = DATA_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"{filename} not found. Run: python -m src.additional_audits"
        )
    df = pd.read_csv(path)
    audited = audit_function(df)
    return audited


if __name__ == "__main__":
    generate_extended_datasets()
