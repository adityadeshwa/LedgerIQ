
import pandas as pd
from pathlib import Path

# 1. Load Rule Engine results
rule_df = pd.read_csv("reports/rule_audit_results.csv")

# 2. Load ML results
ml_df = pd.read_csv("reports/ml_audit_results.csv")

# 3. Load original transaction details
expense_df = pd.read_csv("data/expenses.csv")

transaction_columns = [
    "transaction_id",
    "date",
    "vendor",
    "department",
    "employee",
    "category",
    "amount",
    "approval_limit",
    "invoice_number",
    "payment_mode"
]

transaction_df = expense_df[transaction_columns]

# 4. Select detection results
rule_columns = [
    "transaction_id",
    "rule_flag",
    "risk_reasons"
]

ml_columns = [
    "transaction_id",
    "ml_prediction",
    "anomaly_score"
]

# 5. Merge all results
df = transaction_df.merge(
    rule_df[rule_columns],
    on="transaction_id",
    how="inner"
).merge(
    ml_df[ml_columns],
    on="transaction_id",
    how="inner"
)
# 5. Create Combined OR detection
df["combined_flag"] = (
    (df["rule_flag"] == True) |
    (df["ml_prediction"] == 1)
)

# 6. Create detection method
df["detection_method"] = "Not Flagged"

df.loc[
    (df["rule_flag"] == True) &
    (df["ml_prediction"] == 1),
    "detection_method"
] = "Rule + ML"

df.loc[
    (df["rule_flag"] == True) &
    (df["ml_prediction"] == 0),
    "detection_method"
] = "Rule Only"

df.loc[
    (df["rule_flag"] == False) &
    (df["ml_prediction"] == 1),
    "detection_method"
] = "ML Only"

# 7. Create risk status
df["risk_status"] = df["combined_flag"].map({
    True: "Needs Investigation",
    False: "No Flag"
})

# 8. Save results
Path("reports").mkdir(exist_ok=True)

output_path = "reports/combined_audit_results.csv"

df.to_csv(output_path, index=False)

# 9. Display summary
print("\nLEDGERIQ COMBINED DETECTION ENGINE")
print("=" * 45)

print("Total Transactions:", len(df))
print("Combined Flagged:", df["combined_flag"].sum())
print("Not Flagged:", (~df["combined_flag"]).sum())

print("\nDetection Method Breakdown:")
print(df["detection_method"].value_counts().to_string())

print("\nRisk Status Breakdown:")
print(df["risk_status"].value_counts().to_string())

print("\nRESULTS SAVED TO:", output_path)
print("\nCOMBINED DETECTION COMPLETED")
