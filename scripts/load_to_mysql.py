import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def get_db_url():
    required_vars = ["DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"]
    missing = [name for name in required_vars if not os.getenv(name)]
    if missing:
        raise ValueError(
            "Missing required database environment variables: " + ", ".join(missing)
        )

    db_user = os.getenv("DB_USER")
    db_password = quote_plus(os.getenv("DB_PASSWORD"))
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")

    return f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


def load_data(csv_path="data/cleaned_earthquakes.csv", table_name="earthquakes"):
    csv_file = Path(csv_path)
    if not csv_file.is_absolute():
        csv_file = BASE_DIR / csv_file

    if not csv_file.exists():
        raise FileNotFoundError(
            f"CSV file not found: {csv_file}. "
            "Run fetch_data.py and clean_data.py first, or pass a valid path."
        )

    df = pd.read_csv(csv_file)
    engine = create_engine(get_db_url())
    df.to_sql(table_name, con=engine, if_exists="replace", index=False)
    print(f"Loaded {len(df)} rows into table '{table_name}'")


if __name__ == "__main__":
    try:
        load_data()
    except Exception as exc:
        raise SystemExit(f"Load failed: {exc}") from exc