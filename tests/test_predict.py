"""Tests for src/predict.py — T-10 and T-11."""
import json

import numpy as np
import pandas as pd
import pytest


def _train_temp_models(tmp_path, monkeypatch):
    """Train minimal models into tmp_path; patch the paths in src.model."""
    import src.model as mod
    monkeypatch.setattr(mod, "_MODELS_DIR",   str(tmp_path))
    monkeypatch.setattr(mod, "METADATA_PATH", str(tmp_path / "metadata.json"))
    monkeypatch.setattr(mod, "_LR_PATH",      str(tmp_path / "lr.joblib"))
    monkeypatch.setattr(mod, "_RF_PATH",      str(tmp_path / "rf.joblib"))

    np.random.seed(42)
    n = 200
    X = pd.DataFrame({
        "content_type":   np.random.choice(["Reel", "Image", "Video"], n),
        "posting_hour":   np.random.randint(0, 24, n),
        "day_of_week":    np.random.choice(
            ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], n
        ),
        "caption_length": np.random.randint(0, 300, n),
        "hashtags_count": np.random.randint(0, 20, n),
    })
    y = pd.Series(np.random.randint(100, 5000, n), name="views")
    result = mod.train(X, y)
    return result


def _sample_row() -> pd.DataFrame:
    return pd.DataFrame([{
        "content_type":   "Reel",
        "posting_hour":   9,
        "day_of_week":    "Monday",
        "caption_length": 120,
        "hashtags_count": 8,
    }])


# T-10 — Single-row prediction returns a non-negative numeric view estimate
def test_predict_returns_nonnegative_number(tmp_path, monkeypatch):
    import src.predict as pmod
    _train_temp_models(tmp_path, monkeypatch)

    import src.model as mod
    monkeypatch.setattr(mod, "METADATA_PATH", str(tmp_path / "metadata.json"))
    monkeypatch.setattr(mod, "_LR_PATH",      str(tmp_path / "lr.joblib"))
    monkeypatch.setattr(mod, "_RF_PATH",      str(tmp_path / "rf.joblib"))

    result = pmod.predict(_sample_row())
    assert isinstance(result["predicted_views"], float)
    assert result["predicted_views"] >= 0


# T-11 — Tertile classification returns correct Low/Medium/High label
def test_tertile_classification(tmp_path, monkeypatch):
    import src.predict as pmod
    train_result = _train_temp_models(tmp_path, monkeypatch)

    import src.model as mod
    monkeypatch.setattr(mod, "METADATA_PATH", str(tmp_path / "metadata.json"))
    monkeypatch.setattr(mod, "_LR_PATH",      str(tmp_path / "lr.joblib"))
    monkeypatch.setattr(mod, "_RF_PATH",      str(tmp_path / "rf.joblib"))

    lo, hi = train_result["thresholds"]
    result = pmod.predict(_sample_row())

    predicted = result["predicted_views"]
    label     = result["label"]
    if predicted < lo:
        assert label == "Low"
    elif predicted <= hi:
        assert label == "Medium"
    else:
        assert label == "High"


# Prediction result always contains required keys
def test_predict_result_keys(tmp_path, monkeypatch):
    import src.predict as pmod
    _train_temp_models(tmp_path, monkeypatch)

    import src.model as mod
    monkeypatch.setattr(mod, "METADATA_PATH", str(tmp_path / "metadata.json"))
    monkeypatch.setattr(mod, "_LR_PATH",      str(tmp_path / "lr.joblib"))
    monkeypatch.setattr(mod, "_RF_PATH",      str(tmp_path / "rf.joblib"))

    result = pmod.predict(_sample_row())
    for key in ("predicted_views", "label", "thresholds", "best_model"):
        assert key in result


# Label is always one of the three valid values
def test_predict_label_valid(tmp_path, monkeypatch):
    import src.predict as pmod
    _train_temp_models(tmp_path, monkeypatch)

    import src.model as mod
    monkeypatch.setattr(mod, "METADATA_PATH", str(tmp_path / "metadata.json"))
    monkeypatch.setattr(mod, "_LR_PATH",      str(tmp_path / "lr.joblib"))
    monkeypatch.setattr(mod, "_RF_PATH",      str(tmp_path / "rf.joblib"))

    result = pmod.predict(_sample_row())
    assert result["label"] in ("Low", "Medium", "High")
