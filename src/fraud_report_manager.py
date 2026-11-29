
import pandas as pd
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "reports"

REPORTS = {
    "Fraud Predictions": "fraud_predictions.csv",
    "Fraud Detection Results": "fraud_detection_results.csv",
    "Threshold Comparison": "fraud_threshold_comparison.csv",
    "Model Experiments": "fraud_model_experiments.csv",
    "Probability Calibration": "fraud_probability_calibration.csv",
    "Risk Summary": "fraud_risk_summary.csv",
    "Category Risk Summary": "fraud_category_risk_summary.csv",
    "Risk Classification": "fraud_risk_classification.csv",
    "Model Card": "fraud_model_card.md",
    "Data Drift": "fraud_data_drift.csv",
    "Feature Importance": "fraud_feature_importance.csv",
}


def inspect_report(filename):

    path = REPORT_DIR / filename

    if not path.exists():
        return {
            "status": "Not Generated",
            "records": None,
            "size_kb": None
        }

    size_kb = round(path.stat().st_size / 1024, 2)

    if path.suffix.lower() == ".csv":
        try:
            records = sum(
                1 for _ in open(
                    path,
                    "r",
                    encoding="utf-8"
                )
            ) - 1

            return {
                "status": "Available",
                "records": max(records, 0),
                "size_kb": size_kb
            }

        except Exception:
            return {
                "status": "Read Error",
                "records": None,
                "size_kb": size_kb
            }

    return {
        "status": "Available",
        "records": None,
        "size_kb": size_kb
    }


def main():

    print("\n========== LEDGERIQ REPORT MANAGER ==========")

    results = []

    for report_name, filename in REPORTS.items():

        info = inspect_report(filename)

        results.append({
            "report_name": report_name,
            "filename": filename,
            **info
        })

    report_index = pd.DataFrame(results)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = REPORT_DIR / "fraud_report_index.csv"

    report_index.to_csv(
        output_file,
        index=False
    )

    print(report_index.to_string(index=False))

    available = (
        report_index["status"] == "Available"
    ).sum()

    print("\nTotal reports:", len(REPORTS))
    print("Available reports:", available)
    print("Not generated:", len(REPORTS) - available)

    print("\nReport index saved:", output_file)


if __name__ == "__main__":
    main()
