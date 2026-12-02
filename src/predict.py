import numpy as np
import pandas as pd

from src.model import load_trained_models


def predict(feature_row: pd.DataFrame) -> dict:
    pipes, metadata = load_trained_models()
    best = metadata["best_model"]
    thresholds = metadata["thresholds"]

    pipe = pipes[best]
    y_pred = float(pipe.predict(feature_row)[0])
    y_pred = max(0.0, y_pred)

    spread = None
    if best == "random_forest":
        pre   = pipe.named_steps["pre"]
        reg   = pipe.named_steps["reg"]
        X_t   = pre.transform(feature_row)
        tree_preds = np.array([t.predict(X_t)[0] for t in reg.estimators_])
        spread = {
            "min":  float(tree_preds.min()),
            "max":  float(tree_preds.max()),
            "std":  float(tree_preds.std()),
            "p10":  float(np.percentile(tree_preds, 10)),
            "p90":  float(np.percentile(tree_preds, 90)),
            "predictions": tree_preds.tolist(),
        }

    lo, hi = thresholds
    if y_pred < lo:
        label = "Low"
    elif y_pred <= hi:
        label = "Medium"
    else:
        label = "High"

    return {
        "predicted_views": y_pred,
        "label":           label,
        "thresholds":      thresholds,
        "spread":          spread,
        "best_model":      best,
    }
