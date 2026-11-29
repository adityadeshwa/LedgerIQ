
import pandas as pd
import numpy as np

from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    roc_auc_score
)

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
# MODEL CONFIGURATIONS
# =====================================================

MODEL_CONFIGS = [

    {
        "name": "Baseline RF",
        "n_estimators": 100,
        "min_samples_leaf": 2,
        "max_features": "sqrt"
    },

    {
        "name": "RF 150 Trees",
        "n_estimators": 150,
        "min_samples_leaf": 2,
        "max_features": "sqrt"
    },

    {
        "name": "RF Leaf 4",
        "n_estimators": 100,
        "min_samples_leaf": 4,
        "max_features": "sqrt"
    },

    {
        "name": "RF Leaf 5",
        "n_estimators": 100,
        "min_samples_leaf": 5,
        "max_features": "sqrt"
    }

]


# =====================================================
# THRESHOLD SELECTION
# =====================================================

def find_best_threshold(y_true, probabilities):

    thresholds = np.arange(
        0.20,
        0.71,
        0.01
    )

    best_threshold = 0.50
    best_f1 = 0

    for threshold in thresholds:

        predictions = (
            probabilities >= threshold
        ).astype(int)

        score = f1_score(
            y_true,
            predictions,
            zero_division=0
        )

        if score > best_f1:

            best_f1 = score
            best_threshold = threshold

    return float(best_threshold)


# =====================================================
# MAIN EXPERIMENT
# =====================================================

def main():

    print("\nLoading Fraud Dataset...")

    train, test = load_fraud_data()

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

    results = []

    # =================================================
    # RUN MODEL CONFIGURATIONS
    # =================================================

    for config in MODEL_CONFIGS:

        print("\n" + "=" * 55)
        print("Training:", config["name"])
        print("=" * 55)

        model = RandomForestClassifier(

            n_estimators=config["n_estimators"],

            min_samples_leaf=config["min_samples_leaf"],

            max_features=config["max_features"],

            class_weight="balanced",

            random_state=42,

            n_jobs=-1

        )

        model.fit(
            X_train,
            y_train
        )

        probabilities = model.predict_proba(
            X_validation
        )[:, 1]

        threshold = find_best_threshold(
            y_validation,
            probabilities
        )

        predictions = (
            probabilities >= threshold
        ).astype(int)

        precision = precision_score(
            y_validation,
            predictions,
            zero_division=0
        )

        recall = recall_score(
            y_validation,
            predictions,
            zero_division=0
        )

        f1 = f1_score(
            y_validation,
            predictions,
            zero_division=0
        )

        pr_auc = average_precision_score(
            y_validation,
            probabilities
        )

        roc_auc = roc_auc_score(
            y_validation,
            probabilities
        )

        results.append({

            "model": config["name"],

            "threshold": threshold,

            "precision": precision,

            "recall": recall,

            "f1_score": f1,

            "pr_auc": pr_auc,

            "roc_auc": roc_auc

        })

        print("Threshold:", round(threshold, 4))
        print("Precision:", round(precision, 4))
        print("Recall:", round(recall, 4))
        print("F1 Score:", round(f1, 4))
        print("PR-AUC:", round(pr_auc, 4))
        print("ROC-AUC:", round(roc_auc, 4))

    # =================================================
    # SAVE COMPARISON
    # =================================================

    report = pd.DataFrame(results)

    report = report.sort_values(
        "f1_score",
        ascending=False
    )

    report.to_csv(
        REPORT_DIR / "fraud_model_experiments.csv",
        index=False
    )

    print("\n========== MODEL COMPARISON ==========")

    print(
        report.to_string(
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

    print("\nExperiment report saved.")

    print("\nModel experiments completed!")


if __name__ == "__main__":
    main()
