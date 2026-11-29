
import pandas as pd
from pathlib import Path

# Load expense data
df = pd.read_csv("data/expenses.csv")

# Prepare audit columns
df["rule_flag"] = False
df["risk_reasons"] = ""

def add_flag(mask, reason):
    df.loc[mask, "rule_flag"] = True

    existing = df.loc[mask, "risk_reasons"]

    df.loc[mask, "risk_reasons"] = existing.apply(
        lambda x: f"{x}; {reason}" if x else reason
    )

# RULE 1: Duplicate invoices
duplicate_mask = df.duplicated(
    subset=["vendor", "invoice_number"],
    keep=False
)
add_flag(duplicate_mask, "Duplicate invoice detected")

# RULE 2: Expenses exceeding approval limit
over_limit_mask = df["amount"] > df["approval_limit"]
add_flag(over_limit_mask, "Expense exceeds approval limit")

# RULE 3: Expenses unusually close to approval limit
near_limit_mask = (
    (df["amount"] >= df["approval_limit"] * 0.96) &
    (df["amount"] <= df["approval_limit"])
)
add_flag(
    near_limit_mask,
    "Expense unusually close to approval limit"
)

# RULE 4: Round amount transactions
round_mask = (
    (df["amount"] % 1000 == 0) &
    (df["amount"] >= 1000)
)
add_flag(round_mask, "Round amount transaction")

# RULE 5: Weekend expenses
df["date"] = pd.to_datetime(df["date"])
# RULE 5: Weekend expense indicator
weekend_mask = df["date"].dt.dayofweek >= 5
df["weekend_indicator"] = weekend_mask

# RULE 6: First recorded vendor transaction with high payment
vendor_first = ~df.duplicated(subset=["vendor"], keep="first")
new_vendor_mask = vendor_first & (df["amount"] >= 20000)
add_flag(new_vendor_mask, "First recorded vendor transaction with high amount")

# RULE 7: Potential bill splitting
group_columns = ["employee", "date", "vendor", "category"]

df["group_total"] = df.groupby(group_columns)["amount"].transform("sum")
df["group_count"] = df.groupby(group_columns)["transaction_id"].transform("count")

bill_split_mask = (
    (df["group_count"] > 1) &
    (df["group_total"] > df["approval_limit"])
)
add_flag(bill_split_mask, "Potential bill splitting")

# Save results
Path("reports").mkdir(exist_ok=True)
output_path = "reports/rule_audit_results.csv"
df.to_csv(output_path, index=False)

# Display results
flagged = df[df["rule_flag"]]

print("\nTOTAL TRANSACTIONS:", len(df))
print("TOTAL FLAGGED:", len(flagged))
print("FLAGGED PERCENTAGE:", round(len(flagged) / len(df) * 100, 2), "%")

print("\nTOP 10 FLAGGED TRANSACTIONS:")
print(
    flagged[
        ["transaction_id", "vendor", "employee", "amount", "risk_reasons"]
    ].head(10).to_string(index=False)
)

print("\nRULE ENGINE RESULTS SAVED TO:", output_path)
