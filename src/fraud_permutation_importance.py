
import pandas as pd
import joblib

from pathlib import Path
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score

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


def create_features(df):

    import numpy as np

    df = df.copy()

    transaction_time = pd.to_datetime(
        df["trans_date_trans_time"]
    )

    hour = (
        transaction_time.dt.hour
        + transaction_time.dt.minute / 60
    )

    day = transaction_time.dt.day_of_week
    month = transaction_time.dt.month

    df["hour_sin"] = np.sin(2 * np.pi * hour / 24)
    df["hour_cos"] = np.cos(2 * np.pi * hour / 24)

    df["day_sin"] = np.sin(2 * np.pi * day / 7)
    df["day_cos"] = np.cos(2 * np.pi * day / 7)

    df["month_sin"] = np.sin(2 * np.pi * month / 12)
    df["month_cos"] = np.cos(2 * np.pi * month / 12)

    lat1 = np.radians(df["lat"])
    lon1 = np.radians(df["long"])
    lat2 = np.radians(df["merch_lat"])
    lon2 = np.radians(df["merch_long"])

    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2)
        * np.sin((lon2 - lon1) / 2) ** 2
    )

    a = np.clip(a, 0, 1)

    df["distance_km"] = (
        6371 * 2 * np.arcsin(np.sqrt(a))
    )

    return df[FEATURES]


def main():

    print("\nLoading model and test data...")

    model = joblib.load(
        MODEL_DIR / "fraud_detection_model.pkl"
    )

    test = pd.read_csv(
        DATA_DIR / "fraudTest.csv"
    )

    X_test = create_features(test)
    y_test = test["is_fraud"]

    # Use a reproducible sample to reduce computation time.
    sample = X_test.sample(
        n=min(30000, len(X_test)),
        random_state=42
    )

    y_sample = y_test.loc[sample.index]

    print("\nCalculating Permutation Importance...")
    print("Scoring metric: PR-AUC")
    print("Evaluation sample:", len(sample))

    result = permutation_importance(
        model,
        sample,
        y_sample,
        scoring="average_precision",
        n_repeats=3,
        random_state=42,
        n_jobs=-1
    )

    importance = pd.DataFrame({
        "feature": FEATURES,
        "importance_mean": result.importances_mean,
        "importance_std": result.importances_std
    })

    importance = importance.sort_values(
        by="importance_mean",
        ascending=False
    )

    print("\n========== PERMUTATION IMPORTANCE ==========")

    print(
        importance.to_string(
            index=False,
            formatters={
                "importance_mean": "{:.5f}".format,
                "importance_std": "{:.5f}".format
            }
        )
    )

    REPORT_DIR.mkdir(exist_ok=True)

    importance.to_csv(
        REPORT_DIR / "fraud_permutation_importance.csv",
        index=False
    )

    print("\nPermutation report saved!")
    print(
        "Location: reports/fraud_permutation_importance.csv"
    )


if __name__ == "__main__":
    main()
