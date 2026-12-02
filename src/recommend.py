from datetime import datetime

import pandas as pd


def _best_window(hour_perf: pd.DataFrame, window: int = 3) -> str:
    best_mean, best_start = -1.0, 0
    for start in range(24):
        hrs = [(start + i) % 24 for i in range(window)]
        mean = hour_perf.loc[hour_perf["posting_hour"].isin(hrs), "mean_views"].mean()
        if mean > best_mean:
            best_mean = mean
            best_start = start
    end = (best_start + window - 1) % 24
    return f"{best_start:02d}:00 – {end:02d}:59"


def get_recommendations(df: pd.DataFrame) -> dict:
    content_perf = (
        df.groupby("content_type")["views"]
        .agg(mean_views="mean", median_views="median", count="count")
        .reset_index()
    )
    best_ct_row = content_perf.loc[content_perf["mean_views"].idxmax()]

    hour_perf = (
        df.groupby("posting_hour")["views"]
        .agg(mean_views="mean", count="count")
        .reset_index()
    )
    best_hr_row = hour_perf.loc[hour_perf["mean_views"].idxmax()]

    dow_perf = (
        df.groupby("day_of_week")["views"]
        .agg(mean_views="mean", count="count")
        .reset_index()
    )
    best_dow_row = dow_perf.loc[dow_perf["mean_views"].idxmax()]

    return {
        "content_perf":            content_perf,
        "best_content_type":       str(best_ct_row["content_type"]),
        "best_content_mean_views": float(best_ct_row["mean_views"]),
        "hour_perf":               hour_perf,
        "best_hour":               int(best_hr_row["posting_hour"]),
        "best_hour_mean_views":    float(best_hr_row["mean_views"]),
        "best_hour_window":        _best_window(hour_perf),
        "dow_perf":                dow_perf,
        "best_day":                str(best_dow_row["day_of_week"]),
        "best_day_mean_views":     float(best_dow_row["mean_views"]),
    }


def get_now_recommendation(df: pd.DataFrame) -> dict:
    """Returns best content type and upcoming hour based on current time."""
    now = datetime.now()
    current_hour = now.hour
    current_day = now.strftime("%A")

    day_df = df[df["day_of_week"] == current_day]
    if len(day_df) < 5:
        day_df = df
    best_ct = day_df.groupby("content_type")["views"].mean().idxmax()
    best_ct_views = float(day_df.groupby("content_type")["views"].mean().max())

    upcoming = [(current_hour + i) % 24 for i in range(1, 9)]
    avail = df[df["posting_hour"].isin(upcoming)]
    if len(avail) >= 5:
        best_hr = int(avail.groupby("posting_hour")["views"].mean().idxmax())
    else:
        best_hr = int(df.groupby("posting_hour")["views"].mean().idxmax())

    return {
        "current_hour":            current_hour,
        "current_day":             current_day,
        "best_content_type":       str(best_ct),
        "best_content_mean_views": best_ct_views,
        "best_upcoming_hour":      best_hr,
    }


def get_best_combo(df: pd.DataFrame) -> dict:
    """Best (content_type, posting_hour, day_of_week) combination."""
    combo = (
        df.groupby(["content_type", "day_of_week", "posting_hour"])["views"]
        .agg(mean_views="mean", count="count")
        .reset_index()
    )
    combo = combo[combo["count"] >= 2]
    if combo.empty:
        simple = df.groupby(["content_type", "posting_hour"])["views"].mean().reset_index()
        best = simple.loc[simple["views"].idxmax()]
        return {
            "content_type": str(best["content_type"]),
            "day_of_week":  "Any",
            "posting_hour": int(best["posting_hour"]),
            "mean_views":   float(best["views"]),
        }
    best = combo.loc[combo["mean_views"].idxmax()]
    return {
        "content_type": str(best["content_type"]),
        "day_of_week":  str(best["day_of_week"]),
        "posting_hour": int(best["posting_hour"]),
        "mean_views":   float(best["mean_views"]),
    }
