import requests
import pandas as pd
from datetime import datetime
from dateutil.relativedelta import relativedelta

BASE_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"

def fetch_month(start_date, end_date):
    params = {
        "format": "geojson",
        "starttime": start_date.strftime("%Y-%m-%d"),
        "endtime": end_date.strftime("%Y-%m-%d"),
        "minmagnitude": 2.5
    }
    response = requests.get(BASE_URL, params=params)
    if response.status_code != 200:
        print(f"Failed for {start_date} - {end_date}: {response.status_code}")
        return []

    features = response.json()["features"]
    records = []
    for f in features:
        props = f["properties"]
        geom = f["geometry"]["coordinates"]  # [lon, lat, depth]
        record = props.copy()
        record["longitude"] = geom[0]
        record["latitude"] = geom[1]
        record["depth_km"] = geom[2]
        records.append(record)
    return records

def fetch_last_n_years(years=5):
    all_records = []
    end = datetime.today()
    start = end - relativedelta(years=years)

    current = start
    while current < end:
        next_month = current + relativedelta(months=1)
        print(f"Fetching {current.date()} to {next_month.date()}...")
        all_records.extend(fetch_month(current, next_month))
        current = next_month

    df = pd.DataFrame(all_records)
    return df

if __name__ == "__main__":
    df = fetch_last_n_years(years=5)
    print(df.shape)
    print(df.head())
    df.to_csv("data/raw_earthquakes.csv", index=False)
    print("Saved to data/raw_earthquakes.csv")