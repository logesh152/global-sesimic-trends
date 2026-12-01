import pandas as pd
import re
import numpy as np

try:
    from country_names import normalize_country
except ImportError:  # imported as a package, e.g. from the dashboard
    from scripts.country_names import normalize_country


def extract_country(place):
    if pd.isna(place):
        return "Unknown"
    match = re.search(r",\s*([A-Za-z.\-'\s&]+)$", place)
    if match:
        return match.group(1).strip()
    return place.strip()

def clean_data(input_path="data/raw_earthquakes.csv", output_path="data/cleaned_earthquakes.csv"):
    df = pd.read_csv(input_path)

    # Convert datetime fields (USGS gives epoch milliseconds)
    df["time"] = pd.to_datetime(df["time"], unit="ms", errors="coerce")
    df["updated"] = pd.to_datetime(df["updated"], unit="ms", errors="coerce")

    # Clean text fields
    df["country"] = df["place"].apply(extract_country)
    # `country` is only the suffix from `place`; `country_name` resolves it
    # to a real country and is NULL for oceanic ridges and other regions.
    df["country_name"] = df["country"].apply(normalize_country)
    if "alert" in df.columns:
        df["alert"] = df["alert"].str.lower()

    text_cols = ["magType", "status", "type", "net", "sources", "types"]
    for col in text_cols:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Clean numeric fields
    numeric_cols = ["mag", "depth_km", "nst", "dmin", "rms", "gap",
                     "magError", "depthError", "magNst", "sig"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].fillna(df[col].median())

    # Derived columns
    df["year"] = df["time"].dt.year
    df["month"] = df["time"].dt.month
    df["day"] = df["time"].dt.day
    df["day_of_week"] = df["time"].dt.day_name()
    df["hour"] = df["time"].dt.hour

    df["depth_category"] = np.where(df["depth_km"] < 70, "Shallow",
                             np.where(df["depth_km"] < 300, "Intermediate", "Deep"))

    df["strong_flag"] = np.where(df["mag"] >= 6.0, "Strong/Destructive", "Moderate/Light")

    df.to_csv(output_path, index=False)
    print(f"Cleaned data saved to {output_path}, shape: {df.shape}")
    return df

if __name__ == "__main__":
    clean_data()