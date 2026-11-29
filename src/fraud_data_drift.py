
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "kaggle_fraud"

COLUMNS = [
    "trans_date_trans_time",
    "is_fraud",
    "amt",
    "city_pop",
    "unix_time"
]


def inspect_file(filename):
    df = pd.read_csv(
        DATA_DIR / filename,
        usecols=COLUMNS
    )

    df["trans_date_trans_time"] = pd.to_datetime(
        df["trans_date_trans_time"]
    )

    df["month"] = df["trans_date_trans_time"].dt.to_period("M")

    print(f"\n========== {filename} ==========")

    print("Total transactions:", len(df))
    print("Date range:")
    print(df["trans_date_trans_time"].min())
    print("to", df["trans_date_trans_time"].max())

    print("\nFraud distribution:")
    print(df["is_fraud"].value_counts())

    print("\nMonthly fraud rate (%):")
    monthly = df.groupby("month")["is_fraud"].agg(
        ["count", "sum", "mean"]
    )

    monthly["fraud_rate_percent"] = monthly["mean"] * 100

    print(
        monthly[["count", "sum", "fraud_rate_percent"]]
        .round(3)
    )

    print("\nFeature medians:")
    print(
        df[["amt", "city_pop", "unix_time"]]
        .median()
        .round(2)
    )


if __name__ == "__main__":
    inspect_file("fraudTrain.csv")
    inspect_file("fraudTest.csv")
