from typing import List

import pandas as pd

_DOW_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
_CORR_COLS = ["posting_hour", "caption_length", "hashtags_count",
              "views", "likes", "comments", "shares", "saves"]


def compute_kpis(df: pd.DataFrame) -> dict:
    kpis = {
        "total_posts":          int(len(df)),
        "total_views":          int(df["views"].sum()),
        "avg_views":            float(df["views"].mean()),
        "median_views":         float(df["views"].median()),
        "total_likes":          int(df["likes"].sum()),
        "unique_content_types": int(df["content_type"].nunique()),
    }
    if "engagement_rate" in df.columns:
        kpis["avg_engagement_rate"] = float(df["engagement_rate"].mean())
    return kpis


def content_type_stats(df: pd.DataFrame) -> pd.DataFrame:
    stats = (
        df.groupby("content_type")
        .agg(
            post_count=("views", "count"),
            mean_views=("views", "mean"),
            median_views=("views", "median"),
            total_views=("views", "sum"),
            mean_likes=("likes", "mean"),
            mean_comments=("comments", "mean"),
        )
        .reset_index()
        .sort_values("mean_views", ascending=False)
    )
    return stats


def hour_stats(df: pd.DataFrame) -> pd.DataFrame:
    stats = (
        df.groupby("posting_hour")
        .agg(
            post_count=("views", "count"),
            mean_views=("views", "mean"),
            median_views=("views", "median"),
        )
        .reset_index()
        .sort_values("posting_hour")
    )
    return stats


def weekday_stats(df: pd.DataFrame) -> pd.DataFrame:
    stats = (
        df.groupby("day_of_week")
        .agg(
            post_count=("views", "count"),
            mean_views=("views", "mean"),
            median_views=("views", "median"),
        )
        .reset_index()
    )
    stats["day_of_week"] = pd.Categorical(
        stats["day_of_week"], categories=_DOW_ORDER, ordered=True
    )
    return stats.sort_values("day_of_week").reset_index(drop=True)


def hour_dow_heatmap(df: pd.DataFrame) -> pd.DataFrame:
    pivot = (
        df.groupby(["day_of_week", "posting_hour"])["views"]
        .mean()
        .reset_index()
        .pivot(index="day_of_week", columns="posting_hour", values="views")
    )
    pivot = pivot.reindex([d for d in _DOW_ORDER if d in pivot.index])
    return pivot


def top_posts(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    cols = ["date", "content_type", "posting_hour", "day_of_week", "views", "likes"]
    available = [c for c in cols if c in df.columns]
    return (
        df[available]
        .sort_values("views", ascending=False)
        .head(n)
        .reset_index(drop=True)
    )


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    tmp = df.copy()
    tmp["month"] = tmp["date"].dt.to_period("M").astype(str)
    result = (
        tmp.groupby("month")
        .agg(
            total_views=("views", "sum"),
            avg_views=("views", "mean"),
            post_count=("views", "count"),
        )
        .reset_index()
        .sort_values("month")
    )
    return result


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    cols = [c for c in _CORR_COLS if c in df.columns]
    return df[cols].corr()
