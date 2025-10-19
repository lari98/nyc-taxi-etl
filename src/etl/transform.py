import pandas as pd

# Unified output columns (new + old schema support)
OUT_COLS = [
    "pickup_ts","dropoff_ts","passenger_count","trip_distance",
    "pu_location_id","do_location_id",
    "pickup_longitude","pickup_latitude","dropoff_longitude","dropoff_latitude",
    "fare_amount","tip_amount","total_amount","payment_type"
]

def clean_chunk(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """
    Harmonize both TLC schemas:
    - Newer (2017+): has PULocationID / DOLocationID
    - Older (<=2016): has pickup_longitude/latitude & dropoff_longitude/latitude
    """
    df = df.copy()

    # --- Required datetimes (names differ yellow/green but we parse in pipeline) ---
    # For yellow:
    if "tpep_pickup_datetime" in df.columns:
        df = df.rename(columns={
            "tpep_pickup_datetime": "pickup_ts",
            "tpep_dropoff_datetime": "dropoff_ts",
        })
    # For green:
    if "lpep_pickup_datetime" in df.columns:
        df = df.rename(columns={
            "lpep_pickup_datetime": "pickup_ts",
            "lpep_dropoff_datetime": "dropoff_ts",
        })

    # --- Common numeric fields (if present) ---
    rename_common = {
        "passenger_count": "passenger_count",
        "trip_distance": "trip_distance",
        "fare_amount": "fare_amount",
        "tip_amount": "tip_amount",
        "total_amount": "total_amount",
        "payment_type": "payment_type",
    }
    df = df.rename(columns=rename_common)

    # --- New schema location IDs (2017+) ---
    if "PULocationID" in df.columns:
        df = df.rename(columns={"PULocationID": "pu_location_id"})
    if "DOLocationID" in df.columns:
        df = df.rename(columns={"DOLocationID": "do_location_id"})

    # --- Old schema GPS coords (<=2016) ---
    coord_map = {
        "pickup_longitude": "pickup_longitude",
        "pickup_latitude": "pickup_latitude",
        "dropoff_longitude": "dropoff_longitude",
        "dropoff_latitude": "dropoff_latitude",
    }
    df = df.rename(columns=coord_map)

    # Ensure all expected columns exist (fill missing with NA)
    for col in OUT_COLS:
        if col not in df.columns:
            df[col] = pd.NA

    # Basic quality filters (only when columns exist)
    if "trip_distance" in df:
        df = df[df["trip_distance"].fillna(0) >= 0]
    if "fare_amount" in df:
        df = df[df["fare_amount"].fillna(0) >= 0]
    if "total_amount" in df:
        df = df[df["total_amount"].fillna(0) >= 0]
    if "pickup_ts" in df and "dropoff_ts" in df:
        # keep only rows where both timestamps exist and dropoff >= pickup
        df = df.dropna(subset=["pickup_ts", "dropoff_ts"])
        df = df[df["dropoff_ts"] >= df["pickup_ts"]]

    # Cast types where sensible
    if "passenger_count" in df:
        df["passenger_count"] = df["passenger_count"].fillna(0).astype("Int64")
    for col in ["pu_location_id", "do_location_id", "payment_type"]:
        if col in df:
            df[col] = df[col].astype("Int64")

    # Final column order
    df = df[OUT_COLS]

    return df
