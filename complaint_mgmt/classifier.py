"""
classifier.py — Thin wrapper around the existing complaint_classifier.joblib.
Preserves all original model behaviour; adds latency measurement.
"""

import time
from pathlib import Path

import joblib

MODEL_PATH = Path(__file__).parent.parent / "complaint_classifier.joblib"

# Load once at import time (lightweight: TF-IDF + LogisticRegression)
_model = joblib.load(str(MODEL_PATH))

CATEGORIES = ["Technical", "Billing", "Delivery", "Service", "Account", "Other"]


def classify(text: str) -> dict:
    """
    Classify a complaint text.

    Returns:
        {
            "category":    str,       # predicted label
            "confidence":  float,     # top-class probability (0–100)
            "all_probs":   {str: float},
            "latency_ms":  float,
        }
    """
    start = time.perf_counter()
    prediction = _model.predict([text])[0]
    latency_ms = (time.perf_counter() - start) * 1000

    all_probs: dict[str, float] = {}
    confidence = 0.0

    if hasattr(_model, "predict_proba"):
        probs = _model.predict_proba([text])[0]
        all_probs = {
            cls: round(float(p) * 100, 1)
            for cls, p in zip(_model.classes_, probs)
        }
        confidence = all_probs.get(prediction, 0.0)

    return {
        "category":   prediction,
        "confidence": confidence,
        "all_probs":  all_probs,
        "latency_ms": round(latency_ms, 4),
    }
