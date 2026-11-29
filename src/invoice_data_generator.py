
import pandas as pd
import random
from pathlib import Path
from datetime import datetime, timedelta


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

OUTPUT_PATH = DATA_DIR / "invoices.csv"

random.seed(42)


# =====================================================
# SAMPLE DATA
# =====================================================

vendors = [
    ("V001", "ABC Technologies"),
    ("V002", "Global Supplies"),
    ("V003", "Prime Solutions"),
    ("V004", "Vertex Systems"),
    ("V005", "NextGen Services"),
    ("V006", "Reliable Traders"),
    ("V007", "Digital World"),
    ("V008", "Smart Enterprises")
]

payment_statuses = [
    "Paid",
    "Unpaid",
    "Partially Paid"
]


# =====================================================
# GENERATE INVOICES
# =====================================================

def generate_invoices(number_of_invoices=1000):

    records = []

    start_date = datetime(2025, 1, 1)

    for i in range(1, number_of_invoices + 1):

        vendor_id, vendor_name = random.choice(vendors)

        invoice_number = f"INV-{i:05d}"

        invoice_date = start_date + timedelta(
            days=random.randint(0, 600)
        )

        due_date = invoice_date + timedelta(
            days=random.choice([15, 30, 45, 60])
        )

        subtotal = round(
            random.uniform(1000, 100000),
            2
        )

        tax_rate = random.choice([0.05, 0.12, 0.18])

        tax_amount = round(
            subtotal * tax_rate,
            2
        )

        total_amount = round(
            subtotal + tax_amount,
            2
        )

        payment_status = random.choice(payment_statuses)

        payment_date = None

        if payment_status == "Paid":

            payment_date = due_date - timedelta(
                days=random.randint(0, 20)
            )

        elif payment_status == "Partially Paid":

            payment_date = None

        po_number = (
            f"PO-{random.randint(10000, 99999)}"
            if random.random() > 0.10
            else None
        )

        records.append({

            "invoice_number": invoice_number,
            "vendor_id": vendor_id,
            "vendor_name": vendor_name,
            "invoice_date": invoice_date,
            "due_date": due_date,
            "po_number": po_number,
            "subtotal": subtotal,
            "tax_rate": tax_rate,
            "tax_amount": tax_amount,
            "total_amount": total_amount,
            "payment_status": payment_status,
            "payment_date": payment_date

        })

    df = pd.DataFrame(records)

    # -------------------------------------------------
    # INTRODUCE SAMPLE AUDIT ISSUES
    # -------------------------------------------------

    # Duplicate invoices
    for index in [100, 250, 450]:
        df.loc[index, "invoice_number"] = (
            df.loc[index - 1, "invoice_number"]
        )

    # Incorrect tax calculations
    for index in [150, 350, 550]:
        df.loc[index, "tax_amount"] += 500

        df.loc[index, "total_amount"] = round(
            df.loc[index, "subtotal"]
            + df.loc[index, "tax_amount"],
            2
        )

    # Missing purchase orders
    for index in [200, 400, 600, 800]:
        df.loc[index, "po_number"] = None

    # Invalid negative invoice amount
    for index in [700, 900]:
        df.loc[index, "subtotal"] = -500

    # Save dataset
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUTPUT_PATH, index=False)

    print("Invoice dataset generated successfully.")
    print(f"Total invoices: {len(df):,}")
    print(f"Saved at: {OUTPUT_PATH}")


# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":

    generate_invoices()
