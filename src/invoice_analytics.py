
import pandas as pd
from pathlib import Path


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "reports" / "invoice_audit_results.csv"

REPORT_DIR = BASE_DIR / "reports"

SUMMARY_PATH = REPORT_DIR / "invoice_audit_summary.csv"

VENDOR_PATH = REPORT_DIR / "invoice_vendor_analysis.csv"

ISSUES_PATH = REPORT_DIR / "invoice_issue_analysis.csv"


# =====================================================
# LOAD AUDIT REPORT
# =====================================================

def load_audit_report():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            "Invoice audit report not found. "
            "Generate the audit report first."
        )

    df = pd.read_csv(INPUT_PATH)

    return df


# =====================================================
# OVERALL SUMMARY
# =====================================================

def generate_overall_summary(df):

    total_invoices = len(df)

    flagged_invoices = int(
        df["is_flagged"].sum()
    )

    passed_invoices = (
        total_invoices - flagged_invoices
    )

    total_value = df["total_amount"].sum()

    flagged_value = df.loc[
        df["is_flagged"] == 1,
        "total_amount"
    ].sum()

    duplicate_count = int(
        df["risk_reasons"]
        .str.contains("Duplicate Invoice Number", na=False)
        .sum()
    )

    overdue_count = int(
        df["risk_reasons"]
        .str.contains("Overdue Invoice", na=False)
        .sum()
    )

    summary = pd.DataFrame([{

        "total_invoices": total_invoices,
        "flagged_invoices": flagged_invoices,
        "passed_invoices": passed_invoices,
        "flagged_percentage": round(
            flagged_invoices / total_invoices * 100, 2
        ) if total_invoices else 0,
        "total_invoice_value": round(total_value, 2),
        "flagged_invoice_value": round(flagged_value, 2),
        "duplicate_invoices": duplicate_count,
        "overdue_invoices": overdue_count

    }])

    return summary


# =====================================================
# VENDOR ANALYSIS
# =====================================================

def generate_vendor_analysis(df):

    vendor_summary = (
        df.groupby(
            ["vendor_id", "vendor_name"],
            dropna=False
        )
        .agg(
            total_invoices=("invoice_number", "count"),
            flagged_invoices=("is_flagged", "sum"),
            total_invoice_value=("total_amount", "sum")
        )
        .reset_index()
    )

    vendor_summary["flagged_percentage"] = (
        vendor_summary["flagged_invoices"]
        / vendor_summary["total_invoices"]
        .replace(0, pd.NA)
        * 100
    ).fillna(0).round(2)

    return vendor_summary.sort_values(
        "flagged_invoices",
        ascending=False
    )


# =====================================================
# ISSUE ANALYSIS
# =====================================================

def generate_issue_analysis(df):

    issue_types = [
        "Duplicate Invoice Number",
        "Tax Calculation Mismatch",
        "Total Amount Mismatch",
        "Missing Purchase Order",
        "Invalid Invoice Amount",
        "Invalid Invoice Dates",
        "Overdue Invoice",
        "Payment Date Inconsistency"
    ]

    records = []

    for issue in issue_types:

        mask = df["risk_reasons"].str.contains(
            issue,
            case=False,
            na=False
        )

        records.append({

            "issue_type": issue,
            "affected_invoices": int(mask.sum()),
            "affected_invoice_value": round(
                df.loc[mask, "total_amount"].sum(),
                2
            )

        })

    return pd.DataFrame(records).sort_values(
        "affected_invoices",
        ascending=False
    )


# =====================================================
# SAVE ANALYTICS
# =====================================================

def main():

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df = load_audit_report()

    summary = generate_overall_summary(df)

    vendor_analysis = generate_vendor_analysis(df)

    issue_analysis = generate_issue_analysis(df)

    summary.to_csv(
        SUMMARY_PATH,
        index=False
    )

    vendor_analysis.to_csv(
        VENDOR_PATH,
        index=False
    )

    issue_analysis.to_csv(
        ISSUES_PATH,
        index=False
    )

    print("Invoice analytics generated successfully.")

    print("\nOverall Summary:")
    print(summary.to_string(index=False))

    print("\nIssue Analysis:")
    print(issue_analysis.to_string(index=False))

    print(f"\nReports saved in: {REPORT_DIR}")


if __name__ == "__main__":

    main()
