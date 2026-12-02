import numpy as np
import pandas as pd

REQUIRED_COLUMNS = [
    "date", "content_type", "posting_hour",
    "caption_length", "hashtags_count",
    "views", "likes", "comments", "shares", "saves",
]

_NUMERIC_COLS     = ["posting_hour", "caption_length", "hashtags_count",
                     "views", "likes", "comments", "shares", "saves"]
_CATEGORICAL_COLS = ["content_type"]


def validate_schema(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in _NUMERIC_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in _CATEGORICAL_COLS:
        df[col] = df[col].astype(str)
    return df


def derive_weekday(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["day_of_week"] = df["date"].dt.day_name()
    return df


def impute_missing(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include="number").columns:
        if df[col].isna().any():
            df[col] = df[col].fillna(df[col].median())
    for col in df.select_dtypes(include="object").columns:
        if df[col].isna().any() and df[col].notna().any():
            df[col] = df[col].fillna(df[col].mode()[0])
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates().reset_index(drop=True)


def filter_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.dropna(subset=["date"])
    df = df[df["posting_hour"].between(0, 23)]
    for col in ["caption_length", "hashtags_count", "views", "likes",
                "comments", "shares", "saves"]:
        df = df[df[col] >= 0]
    return df.reset_index(drop=True)


def clean(df: pd.DataFrame) -> pd.DataFrame:
    validate_schema(df)
    df = coerce_types(df)
    df = derive_weekday(df)
    df = impute_missing(df)
    df = remove_duplicates(df)
    df = filter_invalid_rows(df)
    return df.reset_index(drop=True)
