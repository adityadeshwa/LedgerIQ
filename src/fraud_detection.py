
import pandas as pd
import numpy as np
import joblib

from pathlib import Path

from sklearn.ensemble import RandomForestClassifier

from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    average_precision_score,
    roc_auc_score,
    precision_recall_curve,
    precision_score,
    recall_score,
    f1_score
)


# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "kaggle_fraud"
MODEL_DIR = BASE_DIR / "models"
REPORT_DIR = BASE_DIR / "reports"

MODEL_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)


# =====================================================
# MODEL FEATURES
# =====================================================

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


# Thresholds for final comparison
THRESHOLDS = [
    0.30,
    0.32,
    0.34,
    0.35,
    0.36,
    0.37,
    0.38,
    0.39,
    0.40,
    0.45,
    0.50,
    0.5873,
    0.65,
    0.70
]


# =====================================================
# LOAD DATA
# =====================================================

def load_fraud_data():

    train_path = DATA_DIR / "fraudTrain.csv"
    test_path = DATA_DIR / "fraudTest.csv"

    if not train_path.exists():
        raise FileNotFoundError(
            f"Training dataset not found: {train_path}"
        )

    if not test_path.exists():
        raise FileNotFoundError(
            f"Testing dataset not found: {test_path}"
        )

    train = pd.read_csv(train_path)
    test = pd.read_csv(test_path)

    return train, test


# =====================================================
# FEATURE ENGINEERING
# =====================================================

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

    df["hour_sin"] = np.sin(
        2 * np.pi * hour / 24
    )

    df["hour_cos"] = np.cos(
        2 * np.pi * hour / 24
    )

    df["day_sin"] = np.sin(
        2 * np.pi * day / 7
    )

    df["day_cos"] = np.cos(
        2 * np.pi * day / 7
    )

    df["month_sin"] = np.sin(
        2 * np.pi * month / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * month / 12
    )

    lat1 = np.radians(df["lat"])
    lon1 = np.radians(df["long"])

    lat2 = np.radians(df["merch_lat"])
    lon2 = np.radians(df["merch_long"])

    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1)
        * np.cos(lat2)
        * np.sin((lon2 - lon1) / 2) ** 2
    )

    a = np.clip(a, 0, 1)

    df["distance_km"] = (
        6371 * 2 * np.arcsin(np.sqrt(a))
    )

    return df[FEATURES]


# =====================================================
# MODEL CREATION
# =====================================================

def create_model():

    model = RandomForestClassifier(
        n_estimators=100,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
        min_samples_leaf=2
    )

    return model


# =====================================================
# BEST THRESHOLD SELECTION
# =====================================================

def find_best_threshold(y_true, probabilities):

    precision, recall, thresholds = precision_recall_curve(
        y_true,
        probabilities
    )

    precision = precision[:-1]
    recall = recall[:-1]

    f1_scores = (
        2 * precision * recall
        / (precision + recall + 1e-10)
    )

    best_index = np.argmax(f1_scores)

    best_threshold = float(
        thresholds[best_index]
    )

    print("\n========== THRESHOLD OPTIMIZATION ==========")

    print(
        "Best Threshold:",
        round(best_threshold, 4)
    )

    print(
        "Validation Precision:",
        round(precision[best_index], 4)
    )

    print(
        "Validation Recall:",
        round(recall[best_index], 4)
    )

    print(
        "Validation F1:",
        round(f1_scores[best_index], 4)
    )

    return best_threshold


# =====================================================
# THRESHOLD COMPARISON
# =====================================================

def compare_thresholds(y_true, probabilities):

    results = []

    for threshold in THRESHOLDS:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            y_true,
            predictions,
            labels=[0, 1]
        ).ravel()

        precision = precision_score(
            y_true,
            predictions,
            zero_division=0
        )

        recall = recall_score(
            y_true,
            predictions,
            zero_division=0
        )

        f1 = f1_score(
            y_true,
            predictions,
            zero_division=0
        )

        results.append({

            "threshold": threshold,
            "precision": precision,
            "recall": recall,
            "f1_score": f1,
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn,
            "true_positive": tp

        })

    report = pd.DataFrame(results)

    report.to_csv(
        REPORT_DIR / "fraud_threshold_comparison.csv",
        index=False
    )

    print("\n========== THRESHOLD COMPARISON ==========")

    print(
        report.to_string(
            index=False,
            formatters={
                "precision": "{:.4f}".format,
                "recall": "{:.4f}".format,
                "f1_score": "{:.4f}".format
            }
        )
    )

    return report


# =====================================================
# FINAL MODEL EVALUATION
# =====================================================

def evaluate_model(
    model,
    X_test,
    y_test,
    threshold
):

    probabilities = model.predict_proba(
        X_test
    )[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    print("\n========== FINAL TEST EVALUATION ==========")

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0
        )
    )

    matrix = confusion_matrix(
        y_test,
        predictions
    )

    print("\nConfusion Matrix:")
    print(matrix)

    print(
        "\nPR-AUC:",
        round(
            average_precision_score(
                y_test,
                probabilities
            ),
            4
        )
    )

    print(
        "ROC-AUC:",
        round(
            roc_auc_score(
                y_test,
                probabilities
            ),
            4
        )
    )

    print(
        "\nThreshold Used:",
        round(threshold, 4)
    )

    return predictions, probabilities


# =====================================================
# SAVE MODEL RESULTS
# =====================================================

def save_results(
    test,
    y_test,
    predictions,
    probabilities
):

    results = pd.DataFrame({

        "transaction_id": test["trans_num"],
        "amount": test["amt"],
        "merchant": test["merchant"],
        "category": test["category"],
        "actual_fraud": y_test,
        "predicted_fraud": predictions,
        "fraud_probability": probabilities

    })

    results.to_csv(
        REPORT_DIR / "fraud_detection_results.csv",
        index=False
    )


# =====================================================
# MAIN TRAINING PIPELINE
# =====================================================

def main():

    print("\nLoading Fraud Detection Dataset...")

    train, test = load_fraud_data()

    train["trans_date_trans_time"] = pd.to_datetime(
        train["trans_date_trans_time"]
    )

    train = train.sort_values(
        "trans_date_trans_time"
    ).reset_index(drop=True)

    print("\nCreating Time-Based Features...")

    X_train = create_features(train)
    y_train = train["is_fraud"]

    X_test = create_features(test)
    y_test = test["is_fraud"]

    # Chronological 80/20 validation split

    split_index = int(
        len(train) * 0.80
    )

    X_subtrain = X_train.iloc[:split_index]
    X_validation = X_train.iloc[split_index:]

    y_subtrain = y_train.iloc[:split_index]
    y_validation = y_train.iloc[split_index:]

    print("\nTraining Validation Model...")

    validation_model = create_model()

    validation_model.fit(
        X_subtrain,
        y_subtrain
    )

    validation_probabilities = (
        validation_model.predict_proba(
            X_validation
        )[:, 1]
    )

    threshold = find_best_threshold(
        y_validation,
        validation_probabilities
    )

    print("\nTraining Final Model on Full Training Data...")

    final_model = create_model()

    final_model.fit(
        X_train,
        y_train
    )

    # Final evaluation

    predictions, probabilities = evaluate_model(
        final_model,
        X_test,
        y_test,
        threshold
    )

    # Compare multiple thresholds

    compare_thresholds(
        y_test,
        probabilities
    )

    # Save model

    joblib.dump(
        final_model,
        MODEL_DIR / "fraud_detection_model.pkl"
    )

    # Save current F1-optimized threshold

    with open(
        MODEL_DIR / "fraud_detection_threshold.txt",
        "w"
    ) as file:

        file.write(str(threshold))

    # Save predictions

    save_results(
        test,
        y_test,
        predictions,
        probabilities
    )

    print("\n========== FILES SAVED ==========")

    print("Model saved.")
    print("Threshold saved.")
    print("Fraud results saved.")
    print("Threshold comparison report saved.")

    print("\nFraud Detection Training Completed!")


# =====================================================
# RUN
# =====================================================

if __name__ == "__main__":
    main()
