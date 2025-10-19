
import argparse
from pathlib import Path
import pandas as pd
from tqdm import tqdm

from .config import DATA_DIR, DB_FILE
from .extract import get_input_file
from .transform import clean_chunk
from .load import create_tables, insert_rows

def read_csv_in_chunks(csv_path: Path, source: str, chunksize: int = 200_000):
    date_cols = {
        "yellow": ["tpep_pickup_datetime","tpep_dropoff_datetime"],
        "green":  ["lpep_pickup_datetime","lpep_dropoff_datetime"],
    }[source]

    for chunk in pd.read_csv(csv_path, chunksize=chunksize, low_memory=False, parse_dates=date_cols):
        yield chunk

def run_pipeline(month: str, source: str, input_path_or_url: str):
    create_tables(DB_FILE)
    local_file = get_input_file(input_path_or_url, DATA_DIR)

    total_rows = 0
    for raw_chunk in tqdm(read_csv_in_chunks(local_file, source), desc="ETL", unit="chunk"):
        df = clean_chunk(raw_chunk, source)
        insert_rows(DB_FILE, df, source=source, batch_month=month)
        total_rows += len(df)

    print(f"Loaded {total_rows:,} rows into {DB_FILE}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="NYC Taxi ETL → SQLite")
    ap.add_argument("--month", required=True, help="Batch month label, e.g., 2019-01")
    ap.add_argument("--source", choices=["yellow","green"], default="yellow", help="Taxi source")
    ap.add_argument("--input", required=True, help="Path or URL to CSV (e.g., yellow_tripdata_2019-01.csv)")
    args = ap.parse_args()

    run_pipeline(args.month, args.source, args.input)
