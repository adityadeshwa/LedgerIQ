
import pandas as pd
import numpy as np

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import calibration_curve
from sklearn.metrics import brier_score_loss

from src.fraud_detection import (
    load_fraud_data,
    create_features
)


# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(exist_ok=True)


# =====================================================
# MAIN CALIBRATION ANALYSIS
# =====================================================

def main():

    print("\nLoading Fraud Dataset...")

    train, _ = load_fraud_data()

    train["trans_date_trans_time"] = pd.to_datetime(
        train["trans_date_trans_time"]
    )

    train = train.sort_values(
        "trans_date_trans_time"
    ).reset_index(drop=True)

    print("\nCreating Features...")

    X = create_features(train)
    y = train["is_fraud"]

    # Chronological validation split

    split_index = int(len(train) * 0.80)

    X_train = X.iloc[:split_index]
    X_validation = X.iloc[split_index:]

    y_train = y.iloc[:split_index]
    y_validation = y.iloc[split_index:]

    # =================================================
    # TRAIN VALIDATION MODEL
    # =================================================

    print("\nTraining Calibration Model...")

    model = RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
        min_samples_leaf=2
    )

    model.fit(
        X_train,
        y_train
    )

    probabilities = model.predict_proba(
        X_validation
    )[:, 1]

    # =================================================
    # BRIER SCORE
    # =================================================

    brier_score = brier_score_loss(
        y_validation,
        probabilities
    )

    print("\n========== PROBABILITY CALIBRATION ==========")

    print(
        "Brier Score:",
        round(brier_score, 5)
    )

    # =================================================
    # CALIBRATION TABLE
    # =================================================

    actual_rate, predicted_rate = calibration_curve(
        y_validation,
        probabilities,
        n_bins=10,
        strategy="uniform"
    )

    calibration_report = pd.DataFrame({

        "predicted_probability": predicted_rate,

        "actual_fraud_rate": actual_rate

    })

    calibration_report.to_csv(
        REPORT_DIR / "fraud_probability_calibration.csv",
        index=False
    )

    print("\nCalibration Results:")

    print(
        calibration_report.to_string(
            index=False,
            formatters={
                "predicted_probability": "{:.4f}".format,
                "actual_fraud_rate": "{:.4f}".format
            }
        )
    )

    print("\nCalibration report saved.")

    print("\nProbability Calibration Completed!")


if __name__ == "__main__":
    main()
