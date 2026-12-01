from pathlib import Path
import os
import sys

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))
load_dotenv(BASE_DIR / ".env")

from scripts.analytics import PROBLEMS  # noqa: E402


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
            df = pd.read_sql("SELECT * FROM earthquakes", engine)
            df["time"] = pd.to_datetime(df["time"], errors="coerce")
            df["updated"] = pd.to_datetime(df["updated"], errors="coerce")
            return df
        except Exception:
            pass

    csv_path = BASE_DIR / "data" / "cleaned_earthquakes.csv"
    if not csv_path.exists():
        raise FileNotFoundError(
            f"No database data and no CSV data found at {csv_path}. "
            "Run fetch_data.py and clean_data.py first."
        )
    return pd.read_csv(csv_path, parse_dates=["time", "updated"])


def show_chart(problem, result):
    if not problem.chart or result.empty:
        return
    kind, x, y = problem.chart
    data = result.copy()
    if kind != "line" and len(data) > 15:
        data = data.head(15)

    if kind == "line":
        fig = px.line(data, x=x, y=y, markers=True)
    else:
        label_len = data[x].astype(str).str.len().mean()
        horizontal = data[x].dtype == object and label_len > 8
        if horizontal:
            data = data.sort_values(y, ascending=True)
            fig = px.bar(data, x=y, y=x, orientation="h")
        else:
            fig = px.bar(data, x=x, y=y)

    fig.update_layout(
        height=330,
        margin=dict(l=10, r=10, t=10, b=10),
        showlegend=False,
    )
    st.plotly_chart(fig, width="stretch")


def show_problem(problem, df):
    with st.expander(f"{problem.number}. {problem.title}", expanded=False):
        if problem.note:
            st.caption(problem.note)
        result = problem.func(df)
        show_chart(problem, result)
        st.dataframe(result, width="stretch", hide_index=True)
        st.download_button(
            "Download result as CSV",
            result.to_csv(index=False).encode("utf-8"),
            file_name=f"problem_{problem.number:02d}.csv",
            mime="text/csv",
            key=f"download_{problem.number}",
        )


st.set_page_config(page_title="Global Seismic Trends", layout="wide")
st.title("Global Seismic Trends Dashboard")
st.caption("USGS FDSN catalogue, September 2021 to September 2026 (136,861 events).")

df = load_data()
overview_tab, problems_tab = st.tabs(["Overview", "Problem solutions"])


with overview_tab:
    st.sidebar.header("Filters (overview only)")
    year_filter = st.sidebar.multiselect("Year", sorted(df["year"].dropna().unique()))
    mag_range = st.sidebar.slider("Magnitude range", 0.0, 10.0, (2.5, 10.0))

    filtered = df.copy()
    if year_filter:
        filtered = filtered[filtered["year"].isin(year_filter)]
    filtered = filtered[
        (filtered["mag"] >= mag_range[0]) & (filtered["mag"] <= mag_range[1])
    ]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Earthquakes", f"{len(filtered):,}")
    col2.metric("Average magnitude", round(filtered["mag"].mean(), 2))
    col3.metric("Tsunami-flagged", f"{int(filtered['tsunami'].sum()):,}")
    col4.metric("Deep-focus (> 300 km)", f"{int((filtered['depth_km'] > 300).sum()):,}")

    st.subheader("Earthquake locations")
    st.map(
        filtered.rename(columns={"latitude": "lat", "longitude": "lon"})[["lat", "lon"]]
    )

    left, right = st.columns(2)
    with left:
        st.subheader("Earthquakes per year")
        yearly = filtered.groupby("year").size().reset_index(name="count")
        st.plotly_chart(
            px.bar(yearly, x="year", y="count"),
            width="stretch",
        )
    with right:
        st.subheader("Depth vs magnitude")
        st.plotly_chart(
            px.scatter(
                filtered,
                x="depth_km",
                y="mag",
                color="depth_category",
                opacity=0.5,
            ),
            width="stretch",
        )

    st.subheader("Top 10 strongest events")
    top = filtered.nlargest(10, "mag")[["place", "mag", "depth_km", "year", "time"]]
    st.dataframe(top, width="stretch", hide_index=True)


with problems_tab:
    st.write(
        "All 26 answerable questions from the project brief. "
        "Answers use the full dataset, so the sidebar filters do not apply here. "
        "Questions 4, 12, 17 and 29 are not included because they need a "
        "continent field or a distance self-join."
    )

    groups = {
        "Magnitude & depth": [1, 2, 3, 5],
        "Time analysis": [6, 7, 8, 9, 10],
        "Impact & quality": [11, 13, 14, 15, 16, 18, 19, 20],
        "Patterns & trends": [21, 22, 23, 24],
        "Location & reliability": [25, 26, 27, 28, 30],
    }
    by_number = {p.number: p for p in PROBLEMS}

    tabs = st.tabs(list(groups))
    for tab, (name, numbers) in zip(tabs, groups.items()):
        with tab:
            for number in numbers:
                show_problem(by_number[number], df)
