
import pandas as pd
import joblib

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "kaggle_fraud"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

FEATURES = [
    "amt",
    "city_pop",
    "hour_sin",
    "hour_cos",
    "day_sin",
    "day_cos",
    "month_sin",
    "month_cos",
    "distance_km"
]


def main():

    model_path = MODEL_DIR / "fraud_detection_model.pkl"

    model = joblib.load(model_path)

    importance = pd.DataFrame({
        "feature": FEATURES,
        "importance": model.feature_importances_
    })

    importance = importance.sort_values(
        by="importance",
        ascending=False
    )

    print("\n========== LEDGERIQ FEATURE IMPORTANCE ==========")

    print(
        importance.to_string(
            index=False,
            formatters={
                "importance": "{:.4f}".format
            }
        )
    )

    REPORT_DIR.mkdir(exist_ok=True)

    importance.to_csv(
        REPORT_DIR / "fraud_feature_importance.csv",
        index=False
    )

    print("\nFeature importance report saved!")
    print("Location: reports/fraud_feature_importance.csv")


if __name__ == "__main__":
    main()
