
import pandas as pd
from pathlib import Path


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = BASE_DIR / "data" / "invoices.csv"

REPORT_DIR = BASE_DIR / "reports"

OUTPUT_PATH = REPORT_DIR / "invoice_audit_results.csv"


# =====================================================
# LOAD DATA
# =====================================================

def load_invoices():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Invoice dataset not found: {INPUT_PATH}"
        )

    df = pd.read_csv(INPUT_PATH)

    df["invoice_date"] = pd.to_datetime(
        df["invoice_date"], errors="coerce"
    )

    df["due_date"] = pd.to_datetime(
        df["due_date"], errors="coerce"
    )

    df["payment_date"] = pd.to_datetime(
        df["payment_date"], errors="coerce"
    )

    return df


# =====================================================
# AUDIT RULE ENGINE
# =====================================================

def audit_invoices(df):

    results = df.copy()

    results["risk_reasons"] = ""

    results["is_flagged"] = 0

    def add_flag(mask, reason):

        results.loc[mask, "is_flagged"] = 1

        results.loc[mask, "risk_reasons"] = (
            results.loc[mask, "risk_reasons"]
            .apply(
                lambda existing:
                f"{existing}; {reason}".strip("; ")
            )
        )

    # -------------------------------------------------
    # 1. DUPLICATE INVOICE
    # -------------------------------------------------

    duplicate_mask = results.duplicated(
        subset=["invoice_number"],
        keep=False
    )

    add_flag(
        duplicate_mask,
        "Duplicate Invoice Number"
    )

    # -------------------------------------------------
    # 2. TAX CALCULATION MISMATCH
    # -------------------------------------------------

    expected_tax = (
        results["subtotal"] * results["tax_rate"]
    ).round(2)

    tax_mask = (
        (results["tax_amount"] - expected_tax).abs() > 1
    )

    add_flag(
        tax_mask,
        "Tax Calculation Mismatch"
    )

    # -------------------------------------------------
    # 3. TOTAL AMOUNT MISMATCH
    # -------------------------------------------------

    expected_total = (
        results["subtotal"] + results["tax_amount"]
    ).round(2)

    total_mask = (
        (results["total_amount"] - expected_total).abs() > 1
    )

    add_flag(
        total_mask,
        "Total Amount Mismatch"
    )

    # -------------------------------------------------
    # 4. MISSING PURCHASE ORDER
    # -------------------------------------------------

    missing_po_mask = (
        results["po_number"].isna()
        | results["po_number"].astype(str).str.strip().eq("")
    )

    add_flag(
        missing_po_mask,
        "Missing Purchase Order"
    )

    # -------------------------------------------------
    # 5. INVALID AMOUNT
    # -------------------------------------------------

    invalid_amount_mask = (
        results["subtotal"].isna()
        | results["tax_amount"].isna()
        | results["total_amount"].isna()
        | (results["subtotal"] <= 0)
        | (results["tax_amount"] < 0)
        | (results["total_amount"] <= 0)
    )

    add_flag(
        invalid_amount_mask,
        "Invalid Invoice Amount"
    )

    # -------------------------------------------------
    # 6. INVALID DATES
    # -------------------------------------------------

    invalid_date_mask = (
        results["invoice_date"].isna()
        | results["due_date"].isna()
        | (
            results["due_date"].notna()
            & results["invoice_date"].notna()
            & (results["due_date"] < results["invoice_date"])
        )
    )

    add_flag(
        invalid_date_mask,
        "Invalid Invoice Dates"
    )

    # -------------------------------------------------
    # 7. OVERDUE UNPAID INVOICES
    # -------------------------------------------------

    today = pd.Timestamp.today().normalize()

    overdue_mask = (
        results["payment_status"].isin(
            ["Unpaid", "Partially Paid"]
        )
        & results["due_date"].notna()
        & (results["due_date"] < today)
    )

    add_flag(
        overdue_mask,
        "Overdue Invoice"
    )

    # -------------------------------------------------
    # 8. PAYMENT DATE VALIDATION
    # -------------------------------------------------

    invalid_payment_mask = (
        (
            results["payment_status"].eq("Paid")
            & results["payment_date"].isna()
        )
        |
        (
            results["payment_date"].notna()
            & results["due_date"].notna()
            & (results["payment_date"] < results["invoice_date"])
        )
    )

    add_flag(
        invalid_payment_mask,
        "Payment Date Inconsistency"
    )

    # -------------------------------------------------
    # RISK CLASSIFICATION
    # -------------------------------------------------

    results["risk_level"] = results["is_flagged"].map(
        {
            0: "Low",
            1: "Review Required"
        }
    )

    results["audit_status"] = results["is_flagged"].map(
        {
            0: "Passed",
            1: "Flagged"
        }
    )

    return results


# =====================================================
# SAVE REPORT
# =====================================================

def save_report(results):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("Invoice audit report generated.")
    print(f"Total invoices: {len(results):,}")
    print(
        f"Flagged invoices: "
        f"{results['is_flagged'].sum():,}"
    )
    print(f"Report saved at: {OUTPUT_PATH}")


# =====================================================
# MAIN
# =====================================================

def main():

    invoices = load_invoices()

    audited = audit_invoices(invoices)

    save_report(audited)


if __name__ == "__main__":

    main()
