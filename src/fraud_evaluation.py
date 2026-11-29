
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "kaggle_fraud" / "fraudTest.csv"
MODEL_PATH = BASE_DIR / "models" / "fraud_detection_model.pkl"
THRESHOLD_PATH = BASE_DIR / "models" / "fraud_detection_threshold.txt"
RESULT_PATH = BASE_DIR / "reports" / "fraud_evaluation_report.txt"


def main():

    data = pd.read_csv(DATA_PATH)

    if "is_fraud" not in data.columns:
        raise ValueError("Actual fraud labels (is_fraud) are missing.")

    # Import prediction pipeline
    from fraud_predict import prepare_features

    model = joblib.load(MODEL_PATH)

    with open(THRESHOLD_PATH, "r") as file:
        threshold = float(file.read().strip())

    features = prepare_features(data)

    actual = data["is_fraud"].astype(int)
    probabilities = model.predict_proba(features)[:, 1]
    predictions = (probabilities >= threshold).astype(int)

    report = classification_report(
        actual,
        predictions,
        target_names=["Normal", "Fraud"],
        zero_division=0
    )

    matrix = confusion_matrix(actual, predictions)

    pr_auc = average_precision_score(actual, probabilities)
    roc_auc = roc_auc_score(actual, probabilities)

    output = f"""
========== LEDGERIQ FRAUD EVALUATION ==========

Threshold: {threshold}

Classification Report:
{report}

Confusion Matrix:
{matrix}

PR-AUC: {pr_auc:.4f}
ROC-AUC: {roc_auc:.4f}

Total Transactions: {len(data)}
Actual Fraud: {int(actual.sum())}
Predicted Fraud: {int(predictions.sum())}

===============================================
"""

    print(output)

    RESULT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RESULT_PATH.write_text(output, encoding="utf-8")

    print("Evaluation report saved:", RESULT_PATH)


if __name__ == "__main__":
    main()
