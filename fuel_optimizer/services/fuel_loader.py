
from pathlib import Path
from functools import lru_cache
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]

CSV_PATH = BASE_DIR / "data" / "fuel-prices-for-be-assessment.csv"


@lru_cache(maxsize=1)
def load_fuel_data():
    df = pd.read_csv(CSV_PATH)

    df.columns = [
        "station_id",
        "station_name",
        "address",
        "city",
        "state",
        "rack_id",
        "retail_price"
    ]

    df["retail_price"] = pd.to_numeric(
        df["retail_price"], errors="coerce"
    )

    df = df.dropna(subset=["retail_price"])
    df = df[df["retail_price"] > 0]

    return df


def get_fuel_statistics():
    df = load_fuel_data()

    return {
        "total_records": len(df),
        "unique_station_ids": int(df["station_id"].nunique()),
        "minimum_price": round(float(df["retail_price"].min()), 2),
        "maximum_price": round(float(df["retail_price"].max()), 2),
        "average_price": round(float(df["retail_price"].mean()), 2)
    }
