
import pandas as pd
import joblib

from pathlib import Path
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score
)

from src.fraud_detection import create_features


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "kaggle_fraud"
MODEL_DIR = BASE_DIR / "models"


print("\nLoading test dataset...")

test = pd.read_csv(DATA_DIR / "fraudTest.csv")

print("Loading trained model...")

model = joblib.load(
    MODEL_DIR / "fraud_detection_model.pkl"
)

X_test = create_features(test)
y_test = test["is_fraud"]

print("\nGenerating fraud probabilities...")

probabilities = model.predict_proba(X_test)[:, 1]

thresholds = [0.30, 0.40, 0.50, 0.5873, 0.65, 0.70]

print("\n========== THRESHOLD COMPARISON ==========")

print(
    f"{'Threshold':<12}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1':<12}"
    f"{'FP':<10}"
    f"{'FN':<10}"
    f"{'TP':<10}"
)

print("-" * 68)

for threshold in thresholds:

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    precision = precision_score(
        y_test, predictions, zero_division=0
    )

    recall = recall_score(
        y_test, predictions, zero_division=0
    )

    f1 = f1_score(
        y_test, predictions, zero_division=0
    )

    print(
        f"{threshold:<12.4f}"
        f"{precision:<12.4f}"
        f"{recall:<12.4f}"
        f"{f1:<12.4f}"
        f"{fp:<10}"
        f"{fn:<10}"
        f"{tp:<10}"
    )

print("\nThreshold analysis completed.")
