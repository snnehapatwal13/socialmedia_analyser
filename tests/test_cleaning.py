"""Tests for src/cleaning.py — T-01 through T-05."""
import numpy as np
import pandas as pd
import pytest

from src.cleaning import (
    REQUIRED_COLUMNS,
    clean,
    coerce_types,
    derive_weekday,
    filter_invalid_rows,
    impute_missing,
    remove_duplicates,
    validate_schema,
)


def _base_df(n: int = 5) -> pd.DataFrame:
    return pd.DataFrame({
        "date":           ["2024-01-01"] * n,
        "content_type":   ["Reel"] * n,
        "posting_hour":   [10] * n,
        "caption_length": [100] * n,
        "hashtags_count": [5] * n,
        "views":          [1000] * n,
        "likes":          [100] * n,
        "comments":       [20] * n,
        "shares":         [10] * n,
        "saves":          [30] * n,
    })


# T-01 — Schema check rejects a CSV missing a required column
def test_schema_missing_column():
    df = _base_df()
    df = df.drop(columns=["views"])
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_schema(df)


# T-01b — Valid schema passes without error
def test_schema_valid():
    validate_schema(_base_df())  # no exception


# T-02 — Duplicate rows are removed
def test_duplicate_removal():
    # Create 3 distinct rows, then duplicate them → 6 rows → after dedup → 3
    rows = []
    for hour in [8, 12, 20]:
        r = _base_df(1).copy()
        r["posting_hour"] = hour
        rows.append(r)
    unique = pd.concat(rows, ignore_index=True)
    df = pd.concat([unique, unique], ignore_index=True)
    assert len(df) == 6
    cleaned = remove_duplicates(df)
    assert len(cleaned) == 3


# T-03 — Invalid rows are removed (hour out of range, negative values)
def test_invalid_row_filtering():
    df = _base_df(4)
    df.loc[0, "posting_hour"]  = 25   # invalid hour
    df.loc[1, "views"]         = -1   # negative views
    df.loc[2, "caption_length"] = -5  # negative caption length
    # row 3 is valid
    filtered = filter_invalid_rows(df)
    assert len(filtered) == 1
    assert int(filtered["posting_hour"].iloc[0]) == 10


# T-04 — Missing values are imputed by median (numeric) / mode (categorical)
def test_missing_value_imputation():
    df = _base_df(6)
    df.loc[0, "views"]         = np.nan
    df.loc[1, "caption_length"] = np.nan
    df.loc[2, "content_type"]  = np.nan
    imputed = impute_missing(df)
    assert imputed["views"].isna().sum() == 0
    assert imputed["caption_length"].isna().sum() == 0
    assert imputed["content_type"].isna().sum() == 0
    # Numeric median of [1000]*5 is 1000
    assert imputed.loc[0, "views"] == 1000.0


# T-05 — day_of_week is derived from date
def test_weekday_derivation():
    df = _base_df(2)
    df.loc[0, "date"] = "2024-01-01"   # Monday
    df.loc[1, "date"] = "2024-01-06"   # Saturday
    df = coerce_types(df)
    df = derive_weekday(df)
    assert "day_of_week" in df.columns
    assert df.loc[0, "day_of_week"] == "Monday"
    assert df.loc[1, "day_of_week"] == "Saturday"


# T-05b — Full clean pipeline produces a day_of_week column
def test_clean_produces_day_of_week():
    df = _base_df()
    result = clean(df)
    assert "day_of_week" in result.columns
    assert result["day_of_week"].notna().all()


# Full clean pipeline produces no nulls in required columns
def test_clean_no_nulls():
    df = _base_df(10)
    df.loc[2, "views"] = np.nan
    result = clean(df)
    for col in REQUIRED_COLUMNS:
        assert result[col].isna().sum() == 0, f"{col} has nulls after clean"
