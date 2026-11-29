
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    precision_recall_curve,
    average_precision_score,
    roc_auc_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "kaggle_fraud"
REPORT_DIR = BASE_DIR / "reports"

FULL_FEATURES = [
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

REDUCED_FEATURES = [
    "amt",
    "city_pop",
    "hour_sin",
    "hour_cos"
]


def load_data():

    train = pd.read_csv(DATA_DIR / "fraudTrain.csv")
    test = pd.read_csv(DATA_DIR / "fraudTest.csv")

    train["trans_date_trans_time"] = pd.to_datetime(
        train["trans_date_trans_time"]
    )

    train = train.sort_values(
        "trans_date_trans_time"
    ).reset_index(drop=True)

    return train, test


def create_features(df):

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

    return df


def create_model():

    return RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
        min_samples_leaf=2
    )


def select_threshold(y_true, probabilities):

    precision, recall, thresholds = precision_recall_curve(
        y_true,
        probabilities
    )

    precision = precision[:-1]
    recall = recall[:-1]

    f1 = (
        2 * precision * recall
        / (precision + recall + 1e-10)
    )

    best_index = np.argmax(f1)

    return float(thresholds[best_index])


def evaluate_model(name, features, X_train, y_train,
                   X_validation, y_validation, X_test, y_test):

    print(f"\n========== {name} ==========")

    model = create_model()

    model.fit(
        X_train[features],
        y_train
    )

    validation_probabilities = model.predict_proba(
        X_validation[features]
    )[:, 1]

    threshold = select_threshold(
        y_validation,
        validation_probabilities
    )

    test_probabilities = model.predict_proba(
        X_test[features]
    )[:, 1]

    predictions = (
        test_probabilities >= threshold
    ).astype(int)

    results = {
        "model": name,
        "threshold": threshold,
        "precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "f1_score": f1_score(
            y_test, predictions, zero_division=0
        ),
        "pr_auc": average_precision_score(
            y_test, test_probabilities
        ),
        "roc_auc": roc_auc_score(
            y_test, test_probabilities
        )
    }

    print("Threshold:", round(threshold, 4))
    print("Precision:", round(results["precision"], 4))
    print("Recall:", round(results["recall"], 4))
    print("F1:", round(results["f1_score"], 4))
    print("PR-AUC:", round(results["pr_auc"], 4))
    print("ROC-AUC:", round(results["roc_auc"], 4))

    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    return results


def main():

    print("\nLoading dataset...")

    train, test = load_data()

    print("\nCreating features...")

    train_features = create_features(train)
    test_features = create_features(test)

    split_index = int(len(train) * 0.80)

    X_train = train_features.iloc[:split_index]
    X_validation = train_features.iloc[split_index:]

    y_train = train["is_fraud"].iloc[:split_index]
    y_validation = train["is_fraud"].iloc[split_index:]

    X_test = test_features
    y_test = test["is_fraud"]

    model_a = evaluate_model(
        "Model A - All 9 Features",
        FULL_FEATURES,
        X_train,
        y_train,
        X_validation,
        y_validation,
        X_test,
        y_test
    )

    model_b = evaluate_model(
        "Model B - Reduced 4 Features",
        REDUCED_FEATURES,
        X_train,
        y_train,
        X_validation,
        y_validation,
        X_test,
        y_test
    )

    comparison = pd.DataFrame([
        model_a,
        model_b
    ])

    print("\n========== FINAL MODEL COMPARISON ==========")

    print(
        comparison.to_string(
            index=False,
            formatters={
                "threshold": "{:.4f}".format,
                "precision": "{:.4f}".format,
                "recall": "{:.4f}".format,
                "f1_score": "{:.4f}".format,
                "pr_auc": "{:.4f}".format,
                "roc_auc": "{:.4f}".format
            }
        )
    )

    comparison.to_csv(
        REPORT_DIR / "fraud_model_comparison.csv",
        index=False
    )

    print("\nComparison report saved!")
    print("reports/fraud_model_comparison.csv")


if __name__ == "__main__":
    main()
