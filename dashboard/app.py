from pathlib import Path
import os

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def get_db_engine():
    try:
        required = ["DB_USER", "DB_PASSWORD", "DB_HOST", "DB_PORT", "DB_NAME"]
        if any(not os.getenv(name) for name in required):
            return None
        return create_engine(
            f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@"
            f"{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
        )
    except Exception:
        return None


@st.cache_data
def load_data():
    engine = get_db_engine()
    if engine is not None:
        try:
            return pd.read_sql("SELECT * FROM earthquakes", engine)
        except Exception:
            pass

    csv_path = BASE_DIR / "data" / "cleaned_earthquakes.csv"
    if not csv_path.exists():
        raise FileNotFoundError(
            f"No database data and no CSV data found at {csv_path}. "
            "Run fetch_data.py and clean_data.py first."
        )
    return pd.read_csv(csv_path)


st.set_page_config(page_title="Global Seismic Trends", layout="wide")
st.title("🌍 Global Seismic Trends Dashboard")

df = load_data()

# Sidebar filters
st.sidebar.header("Filters")
year_filter = st.sidebar.multiselect("Year", sorted(df["year"].dropna().unique()))
mag_range = st.sidebar.slider("Magnitude range", 0.0, 10.0, (2.5, 10.0))

filtered = df.copy()
if year_filter:
    filtered = filtered[filtered["year"].isin(year_filter)]
filtered = filtered[(filtered["mag"] >= mag_range[0]) & (filtered["mag"] <= mag_range[1])]

col1, col2, col3 = st.columns(3)
col1.metric("Total earthquakes", len(filtered))
col2.metric("Average magnitude", round(filtered["mag"].mean(), 2))
col3.metric("Tsunamis triggered", int(filtered["tsunami"].sum()))

# Map
st.subheader("Earthquake locations")
st.map(filtered.rename(columns={"latitude": "lat", "longitude": "lon"})[["lat", "lon"]])

# Magnitude over time
st.subheader("Earthquakes per year")
yearly = filtered.groupby("year").size().reset_index(name="count")
fig = px.bar(yearly, x="year", y="count")
st.plotly_chart(fig, use_container_width=True)

# Depth vs magnitude
st.subheader("Depth vs Magnitude")
fig2 = px.scatter(filtered, x="depth_km", y="mag", color="depth_category", opacity=0.5)
st.plotly_chart(fig2, use_container_width=True)