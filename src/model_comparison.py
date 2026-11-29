
import pandas as pd

# 1. Load Rule Engine results
rule_df = pd.read_csv("reports/rule_audit_results.csv")

# 2. Load ML results
ml_df = pd.read_csv("reports/ml_audit_results.csv")

# 3. Combine both results
df = rule_df[
    ["transaction_id", "rule_flag", "is_anomaly"]
].merge(
    ml_df[["transaction_id", "ml_prediction"]],
    on="transaction_id"
)

# 4. Actual anomaly labels
actual = df["is_anomaly"] == 1

# 5. Different detection methods
methods = {
    "Rule Engine": df["rule_flag"].astype(bool),
    "ML Model": df["ml_prediction"] == 1,
    "Combined OR": (
        (df["rule_flag"] == True) |
        (df["ml_prediction"] == 1)
    ),
    "Combined AND": (
        (df["rule_flag"] == True) &
        (df["ml_prediction"] == 1)
    )
}

print("\nMETHODS FOUND:", list(methods.keys()))

# 6. Evaluate each method
print("\nMODEL COMPARISON")
print("=" * 65)

for name, predicted in methods.items():
    print("CHECKING METHOD:", name)
    tp = (actual & predicted).sum()
    fp = (~actual & predicted).sum()
    fn = (actual & ~predicted).sum()

    precision = tp / (tp + fp) * 100 if (tp + fp) > 0 else 0
    recall = tp / (tp + fn) * 100 if (tp + fn) > 0 else 0

    print("\nMethod:", name)
    print("True Positives:", tp)
    print("False Positives:", fp)
    print("False Negatives:", fn)
    print("Precision:", round(precision, 2), "%")
    print("Recall:", round(recall, 2), "%")

print("\nCOMPARISON COMPLETED")
