
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

# ==========================================
# 1. REPRODUCIBLE RANDOM DATA
# ==========================================

np.random.seed(42)
random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

TOTAL_RECORDS = 20000
APPROVAL_LIMIT = 5000

# ==========================================
# 2. MASTER DATA
# ==========================================

vendors = [
    "ABC Technologies",
    "Global Supplies",
    "Metro Services",
    "Prime Solutions",
    "City Logistics",
    "Bright Office",
    "NextGen Systems",
    "Universal Traders",
    "Smart Enterprises",
    "Reliable Services",
    "Alpha Consulting",
    "Green Supplies"
]

departments = [
    "IT", "HR", "Finance", "Marketing",
    "Operations", "Sales", "Administration"
]

categories = [
    "Travel", "Office Supplies", "Software",
    "Food", "Equipment", "Maintenance",
    "Training", "Transportation"
]

employees = [
    f"EMP{i:04d}" for i in range(1, 501)
]

approvers = [
    "Manager A", "Manager B", "Manager C",
    "Director A", "Director B"
]

payment_modes = [
    "Credit Card", "Bank Transfer", "UPI", "Cash"
]

# ==========================================
# 3. GENERATE NORMAL TRANSACTIONS
# ==========================================

start_date = datetime(2025, 1, 1)

dates = [
    start_date + timedelta(days=random.randint(0, 364))
    for _ in range(TOTAL_RECORDS)
]

df = pd.DataFrame({
    "transaction_id": [
        f"TXN{i:06d}" for i in range(1, TOTAL_RECORDS + 1)
    ],
    "date": dates,
    "vendor": random.choices(vendors, k=TOTAL_RECORDS),
    "department": random.choices(departments, k=TOTAL_RECORDS),
    "employee": random.choices(employees, k=TOTAL_RECORDS),
    "category": random.choices(categories, k=TOTAL_RECORDS),
    "amount": np.round(
        np.random.uniform(100, 4500, TOTAL_RECORDS), 2
    ),
    "approval_limit": APPROVAL_LIMIT,
    "approver": random.choices(approvers, k=TOTAL_RECORDS),
    "invoice_number": [
        f"INV{i:06d}" for i in range(1, TOTAL_RECORDS + 1)
    ],
    "payment_mode": random.choices(
        payment_modes, k=TOTAL_RECORDS
    ),
    "is_anomaly": 0,
    "anomaly_type": "Normal"
})

# ==========================================
# 4. SELECT 1000 DISTINCT ANOMALOUS ROWS
# ==========================================

selected = np.random.choice(
    df.index,
    size=1000,
    replace=False
)

random.shuffle(selected)

duplicate_indices = selected[0:100].reshape(50, 2)
splitting_indices = selected[100:200].reshape(50, 2)
approval_indices = selected[200:400]
round_indices = selected[400:600]
weekend_indices = selected[600:800]
new_vendor_indices = selected[800:1000]


def mark_anomaly(indices, anomaly_name):
    df.loc[indices, "is_anomaly"] = 1
    df.loc[indices, "anomaly_type"] = anomaly_name


# ==========================================
# 5. DUPLICATE INVOICE ANOMALIES
# 50 duplicate pairs = 100 flagged rows
# ==========================================

for pair_number, pair in enumerate(duplicate_indices, start=1):

    first, second = pair

    vendor = random.choice(vendors)
    invoice = f"DUP-INV-{pair_number:04d}"
    amount = round(random.uniform(1000, 12000), 2)

    for index in [first, second]:
        df.loc[index, "vendor"] = vendor
        df.loc[index, "invoice_number"] = invoice
        df.loc[index, "amount"] = amount

    mark_anomaly(pair, "Duplicate Invoice")


# ==========================================
# 6. BILL SPLITTING ANOMALIES
# 50 groups x 2 bills = 100 flagged rows
# ==========================================

for group_number, pair in enumerate(splitting_indices, start=1):

    first, second = pair

    employee = random.choice(employees)
    vendor = random.choice(vendors)
    department = random.choice(departments)
    category = random.choice(categories)
    transaction_date = start_date + timedelta(
        days=random.randint(0, 364)
    )

    amount_one = round(random.uniform(2600, 4200), 2)
    amount_two = round(random.uniform(2600, 4200), 2)

    for index in [first, second]:
        df.loc[index, "employee"] = employee
        df.loc[index, "vendor"] = vendor
        df.loc[index, "department"] = department
        df.loc[index, "category"] = category
        df.loc[index, "date"] = transaction_date

    df.loc[first, "amount"] = amount_one
    df.loc[second, "amount"] = amount_two

    df.loc[first, "invoice_number"] = (
        f"SPLIT-A-{group_number:04d}"
    )
    df.loc[second, "invoice_number"] = (
        f"SPLIT-B-{group_number:04d}"
    )

    mark_anomaly(pair, "Bill Splitting")


# ==========================================
# 7. APPROVAL LIMIT ANOMALIES
# ==========================================

df.loc[approval_indices, "amount"] = np.round(
    np.random.uniform(4800, 4999, len(approval_indices)), 2
)

mark_anomaly(approval_indices, "Approval Limit")


# ==========================================
# 8. ROUND AMOUNT ANOMALIES
# ==========================================

round_amounts = [1000, 2000, 5000, 10000, 15000]

df.loc[round_indices, "amount"] = np.random.choice(
    round_amounts,
    size=len(round_indices)
)

mark_anomaly(round_indices, "Round Amount")


# ==========================================
# 9. WEEKEND EXPENSE ANOMALIES
# ==========================================

# ==========================================
# 9. WEEKEND EXPENSE ANOMALIES
# ==========================================

weekend_dates = [
    start_date + timedelta(days=day)
    for day in range(365)
    if (start_date + timedelta(days=day)).weekday() >= 5
]

for index in weekend_indices:

    transaction_date = df.loc[index, "date"]

    while transaction_date.weekday() < 5:
        transaction_date += timedelta(days=1)

    if transaction_date.year != 2025:
        transaction_date = random.choice(weekend_dates)

    df.loc[index, "date"] = transaction_date

mark_anomaly(weekend_indices, "Weekend Expense")

# ==========================================
# 10. NEW VENDOR + LARGE PAYMENT ANOMALIES
# ==========================================

for index in new_vendor_indices:

    df.loc[index, "vendor"] = f"New Vendor {index}"
    df.loc[index, "amount"] = round(
        random.uniform(20000, 50000), 2
    )

mark_anomaly(new_vendor_indices, "New Vendor")


# ==========================================
# 11. DATA VALIDATION
# ==========================================

assert len(df) == TOTAL_RECORDS
assert df["transaction_id"].is_unique
assert df["is_anomaly"].sum() == 1000
assert df["amount"].notna().all()
assert (df["amount"] > 0).all()

# Validate duplicate invoice pairs
duplicate_rows = df[
    df.duplicated(
        subset=["vendor", "invoice_number"],
        keep=False
    )
]

assert len(duplicate_rows) == 100

# Validate bill splitting groups
bill_groups = (
    df[df["anomaly_type"] == "Bill Splitting"]
    .groupby(["employee", "date", "vendor", "category"])
    .agg(
        bill_count=("transaction_id", "count"),
        total_amount=("amount", "sum")
    )
)

assert len(bill_groups) == 50
assert (bill_groups["bill_count"] == 2).all()
assert (bill_groups["total_amount"] > APPROVAL_LIMIT).all()

# ==========================================
# 12. SAVE DATASET
# ==========================================

output_path = DATA_DIR / "expenses.csv"

df.to_csv(output_path, index=False)

# ==========================================
# 13. DISPLAY RESULTS
# ==========================================

print("=" * 55)
print("       LEDGERIQ - EXPENSE DATA GENERATOR")
print("=" * 55)

print(f"\nTotal transactions : {len(df)}")
print(f"Normal transactions: {(df['is_anomaly'] == 0).sum()}")
print(f"Anomalous rows     : {(df['is_anomaly'] == 1).sum()}")

print("\nAnomaly distribution:")
print(
    df[df["is_anomaly"] == 1]["anomaly_type"]
    .value_counts()
)

print("\nDuplicate invoice rows:", len(duplicate_rows))
print("Bill splitting groups:", len(bill_groups))

print("\nValidation: PASSED")
print("Dataset saved at:", output_path)

print("\nFirst 5 transactions:")
print(df.head().to_string(index=False))

print("\n" + "=" * 55)
