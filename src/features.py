from typing import List, Tuple

import numpy as np
import pandas as pd

MODEL_FEATURES = [
    "content_type", "posting_hour", "day_of_week",
    "caption_length", "hashtags_count",
]
TARGET = "views"

_POST_PUBLICATION = {"likes", "comments", "shares", "saves",
                     "engagement_rate", "like_rate"}


def add_engagement_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    safe_views = df["views"].replace(0, np.nan)
    df["engagement_rate"] = (
        (df["likes"] + df["comments"] + df["shares"] + df["saves"]) / safe_views
    ).fillna(0)
    df["like_rate"] = (df["likes"] / safe_views).fillna(0)
    return df


def _assert_no_leakage(feature_cols: List[str]) -> None:
    if TARGET in feature_cols:
        raise AssertionError(
            f"Target column '{TARGET}' must not be in the model feature set."
        )
    leaked = _POST_PUBLICATION.intersection(feature_cols)
    if leaked:
        raise AssertionError(
            f"Post-publication columns in feature set: {sorted(leaked)}"
        )


def get_model_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    _assert_no_leakage(MODEL_FEATURES)
    X = df[MODEL_FEATURES].copy()
    y = df[TARGET].copy()
    return X, y
