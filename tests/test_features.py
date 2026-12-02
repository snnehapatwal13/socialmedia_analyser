"""Tests for src/features.py — T-06 and T-07."""
import numpy as np
import pandas as pd
import pytest

from src.features import (
    MODEL_FEATURES,
    TARGET,
    _assert_no_leakage,
    add_engagement_features,
    get_model_features,
)


def _clean_df(n: int = 10) -> pd.DataFrame:
    return pd.DataFrame({
        "date":           pd.date_range("2024-01-01", periods=n),
        "content_type":   ["Reel"] * n,
        "posting_hour":   [10] * n,
        "day_of_week":    ["Monday"] * n,
        "caption_length": [100] * n,
        "hashtags_count": [5] * n,
        "views":          list(range(100, 100 + n)),
        "likes":          [10] * n,
        "comments":       [2] * n,
        "shares":         [1] * n,
        "saves":          [3] * n,
    })


# T-06 — Model feature set contains exactly the five pre-publication columns
def test_model_feature_set_exact():
    df = _clean_df()
    X, y = get_model_features(df)
    assert set(X.columns) == set(MODEL_FEATURES)
    assert len(X.columns) == 5
    assert y.name == TARGET


# T-07 — Leakage assertion raises when a post-publication column is slipped in
def test_leakage_assertion_on_post_pub_column():
    bad_features = MODEL_FEATURES + ["likes"]
    with pytest.raises(AssertionError, match="Post-publication"):
        _assert_no_leakage(bad_features)


# T-07b — Leakage assertion raises if target is in the feature list
def test_leakage_assertion_on_target():
    bad_features = MODEL_FEATURES + [TARGET]
    with pytest.raises(AssertionError, match="Target column"):
        _assert_no_leakage(bad_features)


# Clean five-feature list passes the assertion
def test_leakage_assertion_passes_for_safe_features():
    _assert_no_leakage(MODEL_FEATURES)  # must not raise


# Engagement features are added correctly
def test_engagement_features_added():
    df = _clean_df()
    out = add_engagement_features(df)
    assert "engagement_rate" in out.columns
    assert "like_rate" in out.columns
    assert out["engagement_rate"].isna().sum() == 0
    assert out["like_rate"].isna().sum() == 0


# Engagement features are not part of MODEL_FEATURES
def test_engagement_features_not_in_model_features():
    assert "engagement_rate" not in MODEL_FEATURES
    assert "like_rate" not in MODEL_FEATURES
    assert "likes" not in MODEL_FEATURES
