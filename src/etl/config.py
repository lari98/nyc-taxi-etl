import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT = Path(__file__).resolve().parents[2]   # <- project root
DATA_DIR = Path(os.getenv("DATA_DIR", ROOT / "data"))
DB_DIR   = Path(os.getenv("DB_PATH", ROOT / "db"))
DB_FILE  = DB_DIR / "nyc_taxi.db"

DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_DIR.mkdir(parents=True, exist_ok=True)
