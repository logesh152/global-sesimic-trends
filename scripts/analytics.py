"""Answers to the 30 analyst questions, in pandas.

The dashboard imports PROBLEMS from here. Running the file directly prints
every answer, which is handy for checking the SQL output.

The four questions that need data the USGS feed does not provide
(4, 12, 17, 29) are not in PROBLEMS.
"""

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

try:
    from country_names import normalize_country
except ImportError:
    from scripts.country_names import normalize_country


def load_data(path=None):
    path = Path(path) if path else BASE_DIR / "data" / "cleaned_earthquakes.csv"
    df = pd.read_csv(path, parse_dates=["time", "updated"])
    if "country_name" not in df.columns:
        df["country_name"] = df["country"].apply(normalize_country)
    return df


def _country(df):
    return df[df["country_name"].notna()]


def q01(df):
    out = df.sort_values(["mag", "time"], ascending=[False, True]).head(10)
    return out[["place", "country_name", "mag", "depth_km", "year", "time"]]


def q02(df):
    out = df.sort_values(["depth_km", "time"], ascending=[False, True]).head(10)
    return out[["place", "country_name", "depth_km", "mag", "year", "time"]]


def q03(df):
    out = df[(df["depth_km"] < 50) & (df["mag"] > 7.5)]
    out = out.sort_values(["mag", "time"], ascending=[False, True])
    return out[["place", "mag", "depth_km", "year", "time"]]


def q05(df):
    out = df.groupby("magType").agg(events=("mag", "size"), avg_mag=("mag", "mean"))
    out = out[out["events"] >= 20].sort_values("avg_mag", ascending=False)
    return out.round(3).reset_index()


def q06(df):
    return df.groupby("year").size().rename("events").sort_values(ascending=False).head(1).reset_index()


def q07(df):
    return df.groupby("month").size().rename("events").sort_values(ascending=False).head(1).reset_index()


def q08(df):
    return df.groupby("day_of_week").size().rename("events").sort_values(ascending=False).reset_index()


def q09(df):
    return df.groupby("hour").size().rename("events").reset_index()


def q10(df):
    return df["net"].value_counts().head(5).rename("events").reset_index()


def q11(df):
    # No casualty column: felt reports are the available impact proxy.
    out = (
        df[df["felt"].notna()]
        .groupby(["place", "country_name"])
        .agg(total_felt_reports=("felt", "sum"), events=("felt", "size"), max_mag=("mag", "max"))
        .sort_values("total_felt_reports", ascending=False)
        .head(5)
    )
    return out.reset_index()


def q13(df):
    # No economic-loss column: USGS significance is the impact proxy.
    out = (
        df[df["alert"].notna()]
        .groupby("alert")
        .agg(events=("sig", "size"), avg_significance=("sig", "mean"), avg_mag=("mag", "mean"))
        .sort_values("avg_significance", ascending=False)
    )
    return out.round(2).reset_index()


def q14(df):
    out = df["status"].value_counts().rename("events").to_frame()
    out["pct"] = (out["events"] / out["events"].sum() * 100).round(2)
    return out.reset_index()


def q15(df):
    return df["type"].value_counts().rename("events").reset_index()


def q16(df):
    counts = {}
    for value in df["types"].dropna():
        for item in value.strip(",").split(","):
            item = item.strip()
            if item:
                counts[item] = counts.get(item, 0) + 1
    out = pd.DataFrame({"data_type": list(counts), "events": list(counts.values())})
    return out.sort_values("events", ascending=False).reset_index(drop=True)


def q18(df, threshold=100):
    out = df[df["nst"] > threshold]
    return out.nlargest(20, "nst")[["place", "country_name", "nst", "mag", "gap", "rms", "year"]]


def q19(df):
    return df.groupby("year")["tsunami"].sum().rename("tsunami_flagged").reset_index()


def q20(df):
    out = df["alert"].fillna("none").value_counts().rename("events")
    return out.reset_index().rename(columns={"alert": "alert_level"})


def q21(df):
    out = (
        _country(df)
        .groupby("country_name")
        .agg(events=("mag", "size"), avg_mag=("mag", "mean"))
    )
    out = out[out["events"] >= 50].sort_values("avg_mag", ascending=False).head(5)
    return out.round(3).reset_index()


def q22(df):
    monthly = (
        _country(df)
        .groupby(["country_name", "year", "month"])
        .agg(
            shallow_events=("depth_category", lambda s: int((s == "Shallow").sum())),
            deep_events=("depth_category", lambda s: int((s == "Deep").sum())),
            total_events=("mag", "size"),
        )
        .reset_index()
    )
    both = monthly[(monthly["shallow_events"] > 0) & (monthly["deep_events"] > 0)]
    out = (
        both.groupby("country_name")
        .agg(
            months_with_both=("month", "size"),
            shallow_events=("shallow_events", "sum"),
            deep_events=("deep_events", "sum"),
            total_events=("total_events", "sum"),
        )
        .sort_values(["months_with_both", "total_events"], ascending=False)
    )
    return out.reset_index()


def q23(df):
    out = df.groupby("year").size().rename("total").to_frame()
    out["previous_total"] = out["total"].shift(1)
    out["yoy_growth_pct"] = (out["total"].pct_change() * 100).round(2)
    return out.reset_index()


def q24(df):
    # Regions, not countries: Alaska stays separate from the rest of the US.
    out = df.groupby("country").agg(events=("mag", "size"), avg_mag=("mag", "mean"))
    out = out[out["events"] >= 50]
    out["activity_score"] = (
        0.6 * out["events"] / out["events"].max()
        + 0.4 * out["avg_mag"] / out["avg_mag"].max()
    ).round(4)
    out = out.sort_values("activity_score", ascending=False).head(3)
    return out.round(3).reset_index().rename(columns={"country": "region"})


def q25(df):
    eq = _country(df)
    eq = eq[eq["latitude"].between(-5, 5)]
    out = eq.groupby("country_name").agg(events=("depth_km", "size"), avg_depth_km=("depth_km", "mean"))
    out = out[out["events"] >= 10].sort_values("avg_depth_km", ascending=False)
    return out.round(2).reset_index()


def q26(df):
    out = _country(df).groupby("country_name").agg(
        events=("mag", "size"),
        shallow_events=("depth_category", lambda s: int((s == "Shallow").sum())),
        deep_events=("depth_category", lambda s: int((s == "Deep").sum())),
    )
    out["shallow_deep_ratio"] = (out["shallow_events"] / out["deep_events"]).round(2)
    out = out[(out["events"] >= 20) & (out["deep_events"] >= 5)]
    return out.sort_values("shallow_deep_ratio", ascending=False).head(10).reset_index()


def q27(df):
    avg_tsunami = df.loc[df["tsunami"] == 1, "mag"].mean()
    avg_no = df.loc[df["tsunami"] == 0, "mag"].mean()
    return pd.DataFrame(
        {
            "avg_mag_tsunami": [round(avg_tsunami, 3)],
            "avg_mag_no_tsunami": [round(avg_no, 3)],
            "magnitude_difference": [round(avg_tsunami - avg_no, 3)],
        }
    )


def q28(df):
    out = df.copy()
    out["error_score"] = (
        0.5 * out["gap"] / 360 + 0.5 * out["rms"] / out["rms"].max()
    ).round(4)
    return out.nlargest(20, "error_score")[
        ["place", "country_name", "gap", "rms", "nst", "mag", "year", "error_score"]
    ]


def q30(df):
    deep = _country(df)
    deep = deep[deep["depth_km"] > 300]
    out = deep.groupby("country_name").agg(
        deep_events=("mag", "size"),
        avg_depth_km=("depth_km", "mean"),
        avg_mag=("mag", "mean"),
    )
    out = out.sort_values("deep_events", ascending=False).head(10)
    return out.round(2).reset_index().rename(columns={"country_name": "region"})


@dataclass(frozen=True)
class Problem:
    number: int
    title: str
    func: object
    chart: tuple | None = None
    note: str = ""


PROBLEMS = [
    Problem(1, "Top 10 strongest earthquakes", q01, ("bar", "place", "mag"),
            "The M8.8 Kamchatka event of 29 July 2025 is the largest in the snapshot."),
    Problem(2, "Top 10 deepest earthquakes", q02, ("bar", "place", "depth_km"),
            "All ten are in the Vanuatu-Fiji subduction zone, between 664 and 684 km."),
    Problem(3, "Shallow earthquakes < 50 km with mag > 7.5", q03, None,
            "Eleven events meet both conditions."),
    Problem(5, "Average magnitude per magnitude type", q05, ("bar", "magType", "avg_mag"),
            "mwb and mww average highest because they are used for larger events."),
    Problem(6, "Year with the most earthquakes", q06, ("bar", "year", "events"),
            "2025 leads with 29,202 events; 2021 and 2026 are partial years."),
    Problem(7, "Month with the most earthquakes", q07, ("bar", "month", "events"),
            "July leads with 13,286 events, just ahead of December."),
    Problem(8, "Day of week with the most earthquakes", q08, ("bar", "day_of_week", "events"),
            "Counts are almost flat: 19,198 to 19,842, a spread of about 3%."),
    Problem(9, "Earthquakes per hour of day", q09, ("line", "hour", "events"),
            "No meaningful time-of-day cycle; every hour has 5,408 to 6,050 events."),
    Problem(10, "Most active reporting network", q10, ("bar", "net", "events"),
            "The USGS national network (us) reports 103,940 events, about 76%."),
    Problem(11, "Top 5 places by felt reports (casualty proxy)", q11, ("bar", "place", "total_felt_reports"),
            "USGS has no casualty field. This ranks places by felt reports, not deaths."),
    Problem(13, "Average impact by alert level (economic-loss proxy)", q13, ("bar", "alert", "avg_significance"),
            "USGS has no economic-loss field. Significance is the impact proxy."),
    Problem(14, "Reviewed vs automatic records", q14, ("bar", "status", "events"),
            "99.44% of records are reviewed."),
    Problem(15, "Count by earthquake type", q15, ("bar", "type", "events"),
            "Earthquakes dominate; mining explosions are the largest non-tectonic group."),
    Problem(16, "Earthquakes by data type", q16, ("bar", "data_type", "events"),
            "origin and phase-data appear for almost every event; dyfi for 21,310."),
    Problem(18, "Events with high station coverage (nst > 100)", q18, ("bar", "place", "nst"),
            "8,614 events pass nst > 100. The table shows the 20 best-covered."),
    Problem(19, "Tsunami-flagged events per year", q19, ("bar", "year", "tsunami_flagged"),
            "This is the USGS flag, not a count of confirmed tsunamis."),
    Problem(20, "Earthquakes by alert level", q20, ("bar", "alert_level", "events"),
            "132,759 events have no alert level; red is rare (24)."),
    Problem(21, "Top 5 countries by average magnitude", q21, ("bar", "country_name", "avg_mag"),
            "Remote regions only record larger events, so small countries top this list."),
    Problem(22, "Countries with shallow and deep quakes in the same month", q22,
            ("bar", "country_name", "months_with_both"),
            "19 countries qualify; Tonga, Japan, Indonesia and New Zealand lead with 58-61 months each."),
    Problem(23, "Year-over-year growth in global earthquakes", q23, ("line", "year", "yoy_growth_pct"),
            "2022 jumps because 2021 starts in September; 2026 is a partial year."),
    Problem(24, "Three most seismically active regions", q24, ("bar", "region", "activity_score"),
            "Regions are place suffixes, so Alaska stays separate from the US."),
    Problem(25, "Average depth by country near the equator", q25, ("bar", "country_name", "avg_depth_km"),
            "Philippines has the deepest average within 5 degrees of the equator."),
    Problem(26, "Highest shallow-to-deep ratio by country", q26, ("bar", "country_name", "shallow_deep_ratio"),
            "High ratios mean deep events are rare; read the counts with the ratio."),
    Problem(27, "Magnitude with vs without the tsunami flag", q27, None,
            "Tsunami-flagged events average 1.524 magnitude points higher."),
    Problem(28, "Events with the weakest data reliability", q28, None,
            "Nepal has the largest RMS (11.91 s); Aleutian events have the widest gaps."),
    Problem(30, "Regions with the most deep-focus earthquakes", q30, ("bar", "region", "deep_events"),
            "Fiji alone has 3,728 events deeper than 300 km."),
]

PROBLEM_MAP = {p.number: p for p in PROBLEMS}


def run_all(df):
    return {p.number: p.func(df) for p in PROBLEMS}


if __name__ == "__main__":
    pd.set_option("display.width", 160)
    pd.set_option("display.max_columns", 20)
    df = load_data()
    for problem in PROBLEMS:
        print(f"\n{'=' * 78}\n{problem.number}. {problem.title}\n{'=' * 78}")
        if problem.note:
            print(f"Note: {problem.note}")
        print(problem.func(df).to_string(index=False))
