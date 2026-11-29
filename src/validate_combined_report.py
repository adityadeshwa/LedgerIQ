
import pandas as pd

# Load combined audit report
df = pd.read_csv("reports/combined_audit_results.csv")

print("\nLEDGERIQ REPORT VALIDATION")
print("=" * 40)

# 1. Total records
print("Total Transactions:", len(df))

# 2. Required columns
required_columns = [
    "transaction_id",
    "rule_flag",
    "ml_prediction",
    "combined_flag",
    "detection_method",
    "risk_status"
]

print("\nRequired Columns Check:")
for column in required_columns:
    print(column, ":", "Present" if column in df.columns else "Missing")

# 3. Missing values
print("\nMissing Values:", df[required_columns].isnull().sum().sum())

# 4. Duplicate transaction IDs
print("Duplicate Transaction IDs:", df["transaction_id"].duplicated().sum())

# 5. Combined detection summary
print("\nCombined Flag Distribution:")
print(df["combined_flag"].value_counts().to_string())

print("\nVALIDATION COMPLETED")
