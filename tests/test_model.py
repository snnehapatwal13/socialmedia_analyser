"""Tests for src/model.py — T-08 and T-09."""
import os
import tempfile

import numpy as np
import pandas as pd
import pytest

from src.features import get_model_features


def _sample_X_y(n: int = 200) -> tuple:
    np.random.seed(42)
    df = pd.DataFrame({
        "content_type":   np.random.choice(["Reel", "Image", "Carousel"], n),
        "posting_hour":   np.random.randint(0, 24, n),
        "day_of_week":    np.random.choice(
            ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], n
        ),
        "caption_length": np.random.randint(0, 500, n),
        "hashtags_count": np.random.randint(0, 30, n),
        "views":          np.random.randint(100, 10_000, n),
    })
    return df[
        ["content_type", "posting_hour", "day_of_week", "caption_length", "hashtags_count"]
    ], df["views"]


# T-08 — Both pipelines fit on the sample
def test_both_pipelines_fit():
    from src.model import _build_pipelines
    X, y = _sample_X_y()
    pipes = _build_pipelines()
    assert "linear_regression" in pipes
    assert "random_forest" in pipes
    for name, pipe in pipes.items():
        pipe.fit(X, y)
        preds = pipe.predict(X)
        assert len(preds) == len(y), f"{name}: wrong prediction length"


# T-09 — Metrics are computed and best model is selected by R²
def test_metrics_and_best_model_selection():
    from src.model import _metrics, _select_best, _build_pipelines
    from sklearn.model_selection import train_test_split
    X, y = _sample_X_y(300)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    pipes = _build_pipelines()
    metrics = {}
    for name, pipe in pipes.items():
        pipe.fit(X_train, y_train)
        metrics[name] = _metrics(pipe, X_test, y_test)

    assert "mae" in metrics["linear_regression"]
    assert "rmse" in metrics["random_forest"]
    assert "r2" in metrics["linear_regression"]

    best = _select_best(metrics)
    assert best in ("linear_regression", "random_forest")
    # The winner must have the highest R²
    best_r2 = metrics[best]["r2"]
    for name, m in metrics.items():
        assert best_r2 >= m["r2"] - 1e-9


# Full train() function persists files and returns expected keys
def test_train_persists_and_returns(tmp_path, monkeypatch):
    import src.model as mod
    monkeypatch.setattr(mod, "_MODELS_DIR",   str(tmp_path))
    monkeypatch.setattr(mod, "METADATA_PATH", str(tmp_path / "metadata.json"))
    monkeypatch.setattr(mod, "_LR_PATH",      str(tmp_path / "lr.joblib"))
    monkeypatch.setattr(mod, "_RF_PATH",      str(tmp_path / "rf.joblib"))

    X, y = _sample_X_y(200)
    result = mod.train(X, y)

    assert "metrics"    in result
    assert "best_model" in result
    assert "thresholds" in result
    assert len(result["thresholds"]) == 2
    assert (tmp_path / "metadata.json").exists()
    assert (tmp_path / "lr.joblib").exists()
    assert (tmp_path / "rf.joblib").exists()
