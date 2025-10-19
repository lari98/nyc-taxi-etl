
# NYC Taxi ETL → SQLite (Portfolio Project)

A clean, modular ETL pipeline that loads NYC Taxi trip data (Kaggle/NYC TLC) into SQLite, using chunked CSV reads and basic data quality filters.

## Run
```bash
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Example
python -m src.etl.pipeline --month 2019-01 --source yellow --input "path\to\yellow_tripdata_2019-01.csv"
```

Open `db/nyc_taxi.db` with the VS Code **SQLite** extension and run queries from `sql/example_queries.sql`.

## Structure
```
nyc-taxi-etl/
├─ README.md
├─ requirements.txt
├─ .env                       # optional (DATA_DIR, DB_PATH)
├─ data/                      # raw & processed (auto-created)
├─ db/                        # DB file (auto-created)
├─ sql/
│  └─ example_queries.sql
└─ src/
   └─ etl/
      ├─ __init__.py
      ├─ config.py
      ├─ extract.py
      ├─ transform.py
      ├─ load.py
      └─ pipeline.py
```

## Notes
- SQLite tuned with WAL mode and helpful indexes.
- Chunked inserts via `pandas.to_sql(..., method="multi")` for speed.
- Minimal schema normalized across Yellow/Green sources.
