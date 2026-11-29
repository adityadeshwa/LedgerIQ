
import pandas as pd
import numpy as np

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from pathlib import Path

# ==========================================
# 1. LOAD EXPENSE DATA
# =======================================

df = pd.read_csv("data/expenses.csv")

print("DATA LOADED:", len(df), "transactions")

# ==========================================
# 2. SELECT FEATURES
# ==========================================


# ==========================================
# 2. FEATURE ENGINEERING
# ==========================================

df["date"] = pd.to_datetime(df["date"])

# Amount compared to approval limit
df["amount_to_limit_ratio"] = (
    df["amount"] / df["approval_limit"]
)

# Day and weekend information
df["day_of_week"] = df["date"].dt.dayofweek
df["is_weekend"] = (
    df["day_of_week"] >= 5
).astype(int)

# Vendor transaction frequency
df["vendor_transaction_count"] = (
    df.groupby("vendor")["transaction_id"]
    .transform("count")
)

# Employee transaction frequency
df["employee_transaction_count"] = (
    df.groupby("employee")["transaction_id"]
    .transform("count")
)

# Duplicate invoice frequency
df["invoice_duplicate_count"] = (
    df.groupby(["vendor", "invoice_number"])["transaction_id"]
    .transform("count")
)

# Potential bill splitting indicators
group_columns = [
    "employee", "date", "vendor", "category"
]

df["same_day_group_count"] = (
    df.groupby(group_columns)["transaction_id"]
    .transform("count")
)

df["same_day_group_total"] = (
    df.groupby(group_columns)["amount"]
    .transform("sum")
)

# Round amount indicator
df["is_round_amount"] = (
    (df["amount"] >= 1000) &
    (df["amount"] % 1000 == 0)
).astype(int)

# Select ML features
features = [
    "amount",
    "approval_limit",
    "amount_to_limit_ratio",
    "vendor_transaction_count",
    "employee_transaction_count",
    "invoice_duplicate_count",
    "same_day_group_count",
    "same_day_group_total",
    "is_round_amount"
]


X = df[features].copy()

# ==========================================
# 3. SCALE FEATURES
# ==========================================

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ==========================================
# 4. TRAIN ISOLATION FOREST
# ==========================================

model = IsolationForest(
    n_estimators=200,
    contamination=0.05,
    random_state=42
)

model.fit(X_scaled)

# ==========================================
# 5. PREDICT ANOMALIES
# ==========================================

predictions = model.predict(X_scaled)

df["ml_prediction"] = np.where(
    predictions == -1, 1, 0
)

# ==========================================
# 6. CALCULATE ANOMALY SCORES
# ==========================================

df["anomaly_score"] = -model.decision_function(X_scaled)

# ==========================================
# 7. SAVE RESULTS
# ==========================================

Path("reports").mkdir(exist_ok=True)

output_path = "reports/ml_audit_results.csv"

df.to_csv(output_path, index=False)

# ==========================================
# 8. DISPLAY RESULTS
# ==========================================

print("\nML MODEL RESULTS")
print("--------------------------")

print("Total Transactions:", len(df))

print(
    "ML Flagged Transactions:",
    df["ml_prediction"].sum()
)

print("\nTOP 10 ML ANOMALIES:")

print(
    df.sort_values(
        by="anomaly_score",
        ascending=False
    )[
        [
            "transaction_id",
            "vendor",
            "amount",
            "approval_limit",
            "anomaly_score",
            "ml_prediction"
        ]
    ].head(10).to_string(index=False)
)

print("\nRESULTS SAVED TO:", output_path)
