import json
import os
from typing import Dict, List, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.features import MODEL_FEATURES, TARGET

_MODELS_DIR   = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
METADATA_PATH = os.path.join(_MODELS_DIR, "metadata.json")
_LR_PATH      = os.path.join(_MODELS_DIR, "linear_regression.joblib")
_RF_PATH      = os.path.join(_MODELS_DIR, "random_forest.joblib")

_CAT_FEATURES = ["content_type", "day_of_week"]
_NUM_FEATURES = ["posting_hour", "caption_length", "hashtags_count"]


def _build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), _CAT_FEATURES),
            ("num", StandardScaler(), _NUM_FEATURES),
        ]
    )


def _build_pipelines() -> Dict[str, Pipeline]:
    return {
        "linear_regression": Pipeline(
            [("pre", _build_preprocessor()), ("reg", LinearRegression())]
        ),
        "random_forest": Pipeline(
            [
                ("pre", _build_preprocessor()),
                ("reg", RandomForestRegressor(
                    n_estimators=120, max_depth=12, random_state=42
                )),
            ]
        ),
    }


def _metrics(pipe: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> Dict:
    y_pred = pipe.predict(X_test)
    return {
        "mae":  float(mean_absolute_error(y_test, y_pred)),
        "rmse": float(np.sqrt(mean_squared_error(y_test, y_pred))),
        "r2":   float(r2_score(y_test, y_pred)),
    }


def _select_best(metrics: Dict) -> str:
    return sorted(
        metrics.items(),
        key=lambda kv: (-kv[1]["r2"], kv[1]["rmse"], kv[1]["mae"]),
    )[0][0]


def _feature_importances(rf_pipe: Pipeline) -> Dict:
    pre = rf_pipe.named_steps["pre"]
    reg = rf_pipe.named_steps["reg"]
    try:
        names = pre.get_feature_names_out().tolist()
    except Exception:
        names = [f"f{i}" for i in range(len(reg.feature_importances_))]
    clean_names = [
        n.replace("cat__", "").replace("num__", "") for n in names
    ]
    return {
        "names":  clean_names,
        "values": reg.feature_importances_.tolist(),
    }


def train(X: pd.DataFrame, y: pd.Series) -> Dict:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    pipes = _build_pipelines()
    metrics = {}
    test_preds = {}
    for name, pipe in pipes.items():
        pipe.fit(X_train, y_train)
        metrics[name] = _metrics(pipe, X_test, y_test)
        test_preds[name] = pipe.predict(X_test).tolist()

    best = _select_best(metrics)
    thresholds = [
        float(np.percentile(y, 33.3)),
        float(np.percentile(y, 66.7)),
    ]
    feat_imp = _feature_importances(pipes["random_forest"])

    os.makedirs(_MODELS_DIR, exist_ok=True)
    joblib.dump(pipes["linear_regression"], _LR_PATH)
    joblib.dump(pipes["random_forest"],     _RF_PATH)

    metadata = {
        "best_model":          best,
        "metrics":             metrics,
        "thresholds":          thresholds,
        "features":            MODEL_FEATURES,
        "target":              TARGET,
        "feature_importances": feat_imp,
        "test_actuals":        y_test.tolist(),
        "test_predictions":    test_preds,
        "train_size":          int(len(X_train)),
        "test_size":           int(len(X_test)),
    }
    with open(METADATA_PATH, "w") as fh:
        json.dump(metadata, fh, indent=2)

    return {
        "pipelines":           pipes,
        "metrics":             metrics,
        "best_model":          best,
        "thresholds":          thresholds,
        "feature_importances": feat_imp,
        "test_actuals":        y_test.tolist(),
        "test_predictions":    test_preds,
        "train_size":          int(len(X_train)),
        "test_size":           int(len(X_test)),
    }


def load_trained_models() -> Tuple[Dict, Dict]:
    """Return (pipelines_dict, metadata_dict)."""
    with open(METADATA_PATH) as fh:
        metadata = json.load(fh)
    pipes = {
        "linear_regression": joblib.load(_LR_PATH),
        "random_forest":     joblib.load(_RF_PATH),
    }
    return pipes, metadata


def models_exist() -> bool:
    return all(os.path.exists(p) for p in [METADATA_PATH, _LR_PATH, _RF_PATH])
