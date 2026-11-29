
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from math import radians, sin, cos, asin, sqrt


# =====================================================
# PATHS AND MODEL CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "fraud_detection_model.pkl"
THRESHOLD_PATH = BASE_DIR / "models" / "fraud_detection_threshold.txt"

OUTPUT_PATH = BASE_DIR / "reports" / "fraud_predictions.csv"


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


REQUIRED_COLUMNS = [
    "amt",
    "city_pop",
    "trans_date_trans_time",
    "lat",
    "long",
    "merch_lat",
    "merch_long"
]


# =====================================================
# DISTANCE CALCULATION
# =====================================================

def calculate_distance(lat1, lon1, lat2, lon2):

    lat1, lon1, lat2, lon2 = map(
        radians, [lat1, lon1, lat2, lon2]
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    return 6371 * 2 * asin(sqrt(a))


# =====================================================
# FEATURE PREPARATION AND VALIDATION
# =====================================================

def prepare_features(data):

    if not isinstance(data, pd.DataFrame):
        raise ValueError("Input data must be a Pandas DataFrame.")

    if data.empty:
        raise ValueError("The uploaded file contains no transactions.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    df = data.copy()

    # Convert numeric columns

    numeric_columns = [
        "amt",
        "city_pop",
        "lat",
        "long",
        "merch_lat",
        "merch_long"
    ]

    for col in numeric_columns:

        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    if df[numeric_columns].isna().any().any():
        raise ValueError(
            "Missing or invalid numeric values found in amount, "
            "population or location columns."
        )

    if not np.isfinite(
        df[numeric_columns].to_numpy()
    ).all():
        raise ValueError(
            "Infinite numeric values found in the uploaded file."
        )

    # Basic value validation

    if (df["amt"] < 0).any():
        raise ValueError(
            "Transaction amounts cannot be negative."
        )

    if (df["city_pop"] < 0).any():
        raise ValueError(
            "City population cannot be negative."
        )

    # Validate geographic coordinates

    coordinate_limits = {
        "lat": (-90, 90),
        "merch_lat": (-90, 90),
        "long": (-180, 180),
        "merch_long": (-180, 180)
    }

    for col, (minimum, maximum) in coordinate_limits.items():

        if not df[col].between(minimum, maximum).all():
            raise ValueError(
                f"Invalid geographic coordinates found in {col}."
            )

    # Convert transaction date/time

    transaction_time = pd.to_datetime(
        df["trans_date_trans_time"],
        errors="coerce"
    )

    if transaction_time.isna().any():
        raise ValueError(
            "Invalid transaction date/time values found."
        )

    # Time-based features

    df["hour_sin"] = np.sin(
        2 * np.pi * transaction_time.dt.hour / 24
    )

    df["hour_cos"] = np.cos(
        2 * np.pi * transaction_time.dt.hour / 24
    )

    df["day_sin"] = np.sin(
        2 * np.pi * transaction_time.dt.day_of_week / 7
    )

    df["day_cos"] = np.cos(
        2 * np.pi * transaction_time.dt.day_of_week / 7
    )

    df["month_sin"] = np.sin(
        2 * np.pi * transaction_time.dt.month / 12
    )

    df["month_cos"] = np.cos(
        2 * np.pi * transaction_time.dt.month / 12
    )

    # Customer-to-merchant distance

    df["distance_km"] = [
        calculate_distance(
            lat, lon, merch_lat, merch_lon
        )
        for lat, lon, merch_lat, merch_lon in zip(
            df["lat"],
            df["long"],
            df["merch_lat"],
            df["merch_long"]
        )
    ]

    features = df[FEATURES].copy()

    if features.isna().any().any():
        raise ValueError(
            "Missing feature values found during preparation."
        )

    if not np.isfinite(features.to_numpy()).all():
        raise ValueError(
            "Invalid or infinite feature values found."
        )

    return features


# =====================================================
# LOAD TRAINED MODEL
# =====================================================

def load_fraud_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Trained fraud model not found."
        )

    if not THRESHOLD_PATH.exists():
        raise FileNotFoundError(
            "Model threshold file not found."
        )

    model = joblib.load(MODEL_PATH)

    with open(THRESHOLD_PATH, "r") as file:
        threshold = float(file.read().strip())

    if not 0 <= threshold <= 1:
        raise ValueError(
            "Invalid model threshold."
        )

    return model, threshold


# =====================================================
# PREDICT FROM DATAFRAME
# Used by Streamlit CSV/Excel upload
# =====================================================

def predict_fraud_data(data):

    if data.empty:
        raise ValueError(
            "No transactions available for prediction."
        )

    model, threshold = load_fraud_model()

    features = prepare_features(data)

    probabilities = model.predict_proba(
        features
    )[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    transaction_dates = pd.to_datetime(
        data["trans_date_trans_time"],
        errors="coerce"
    )

    results = pd.DataFrame({

        "transaction_date": transaction_dates,

        "merchant": (
            data["merchant"].fillna("Unknown")
            if "merchant" in data.columns
            else "Unknown"
        ),

        "category": (
            data["category"].fillna("Unknown")
            if "category" in data.columns
            else "Unknown"
        ),

        "amount": pd.to_numeric(
            data["amt"], errors="coerce"
        ),

        "fraud_probability": probabilities,

        "fraud_prediction": predictions,

        "risk_status": np.where(
            predictions == 1,
            "Flagged for Investigation",
            "No Fraud Flag"
        )
    })

    return results


# =====================================================
# ORIGINAL FILE-BASED PREDICTION
# Keeps existing workflow working
# =====================================================

def predict_fraud(input_file):

    data = pd.read_csv(input_file)

    results = predict_fraud_data(data)

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    results.to_csv(
        OUTPUT_PATH,
        index=False
    )

    print("\n========== FRAUD PREDICTION REPORT ==========")

    print("Total Transactions:", len(results))

    print(
        "Flagged Transactions:",
        int(results["fraud_prediction"].sum())
    )

    print(
        "No Fraud Flag:",
        int((results["fraud_prediction"] == 0).sum())
    )

    print(
        "Threshold:",
        load_fraud_model()[1]
    )

    print("\nReport saved at:", OUTPUT_PATH)

    return results


# =====================================================
# MAIN
# =====================================================

if __name__ == "__main__":

    input_file = (
        BASE_DIR / "data" / "kaggle_fraud" / "fraudTest.csv"
    )

    results = predict_fraud(input_file)

    print("\nSample Predictions:")

    print(
        results.head(10).to_string(index=False)
    )
