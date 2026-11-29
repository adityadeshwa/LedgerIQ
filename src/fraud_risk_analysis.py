
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

INPUT_FILE = REPORT_DIR / "fraud_predictions.csv"


def assign_risk_level(probability):

    if probability >= 0.70:
        return "Critical"
    elif probability >= 0.50:
        return "High"
    elif probability >= 0.30:
        return "Medium"
    else:
        return "Low"


def main():

    print("Loading fraud predictions...")

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Prediction report not found: {INPUT_FILE}"
        )

    data = pd.read_csv(INPUT_FILE)

    required_columns = [
        "transaction_date",
        "merchant",
        "category",
        "amount",
        "fraud_probability",
        "fraud_prediction",
        "risk_status"
    ]

    missing = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    data["fraud_probability"] = pd.to_numeric(
        data["fraud_probability"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["fraud_probability"]
    ).copy()

    if data.empty:
        raise ValueError("No valid prediction records found.")

    if not data["fraud_probability"].between(0, 1).all():
        raise ValueError(
            "Fraud probabilities must be between 0 and 1."
        )

    print("Assigning risk levels...")

    data["risk_level"] = data[
        "fraud_probability"
    ].apply(assign_risk_level)

    # Overall risk summary
    risk_summary = (
        data.groupby("risk_level")
        .agg(
            total_transactions=("risk_level", "size"),
            flagged_transactions=("fraud_prediction", "sum"),
            average_probability=("fraud_probability", "mean"),
            total_amount=("amount", "sum")
        )
        .reindex(["Critical", "High", "Medium", "Low"])
        .reset_index()
    )

    # Category-wise analysis
    category_summary = (
        data.groupby("category")
        .agg(
            total_transactions=("category", "size"),
            flagged_transactions=("fraud_prediction", "sum"),
            average_probability=("fraud_probability", "mean"),
            total_amount=("amount", "sum")
        )
        .sort_values(
            "average_probability",
            ascending=False
        )
        .reset_index()
    )

    # Save reports
    risk_summary.to_csv(
        REPORT_DIR / "fraud_risk_summary.csv",
        index=False
    )

    category_summary.to_csv(
        REPORT_DIR / "fraud_category_risk_summary.csv",
        index=False
    )

    data.to_csv(
        REPORT_DIR / "fraud_risk_classification.csv",
        index=False
    )

    print("\n========== RISK SUMMARY ==========")
    print(risk_summary.to_string(index=False))

    print("\n========== TOP RISK CATEGORIES ==========")
    print(category_summary.head(10).to_string(index=False))

    print("\nRisk analysis reports generated successfully.")


if __name__ == "__main__":
    main()
