import sqlite3
from pathlib import Path
import pandas as pd

SCHEMA = """
CREATE TABLE IF NOT EXISTS trips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pickup_ts TEXT NOT NULL,
    dropoff_ts TEXT NOT NULL,
    passenger_count INTEGER,
    trip_distance REAL,

    -- NEWER schema (2017+)
    pu_location_id INTEGER,
    do_location_id INTEGER,

    -- OLDER schema (<=2016)
    pickup_longitude REAL,
    pickup_latitude  REAL,
    dropoff_longitude REAL,
    dropoff_latitude  REAL,

    fare_amount REAL,
    tip_amount REAL,
    total_amount REAL,
    payment_type INTEGER,

    source TEXT NOT NULL,
    batch_month TEXT NOT NULL
);
"""

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_trips_pickup_ts ON trips(pickup_ts);",
    "CREATE INDEX IF NOT EXISTS idx_trips_pu_loc ON trips(pu_location_id);",
    "CREATE INDEX IF NOT EXISTS idx_trips_do_loc ON trips(do_location_id);",
]
# (Optional) You can add indexes on coords if you plan to query by bounding boxes.

def get_conn(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA temp_store=MEMORY;")
    conn.execute("PRAGMA mmap_size=134217728;")
    return conn

def create_tables(db_path: Path):
    with get_conn(db_path) as conn:
        conn.executescript(SCHEMA)
        for idx in INDEXES:
            conn.execute(idx)

def insert_rows(db_path: Path, df: pd.DataFrame, source: str, batch_month: str, chunksize: int = 10_000):
    df = df.copy()
    df["source"] = source
    df["batch_month"] = batch_month

    # --- keep INSERT under SQLite's 999 variable limit ---
    ncols = len(df.columns)                 # variables per row
    max_vars = 999
    max_rows = max(1, max_vars // ncols)    # safe rows per INSERT
    safe_chunksize = min(chunksize, max_rows)

    with get_conn(db_path) as conn:
        df.to_sql(
            "trips",
            conn,
            if_exists="append",
            index=False,
            chunksize=safe_chunksize,       # e.g. <= 62 rows
            method="multi"                  # multi-row INSERTs within limit
        )
