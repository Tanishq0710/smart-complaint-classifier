from flask import Flask, render_template, request, jsonify
import joblib
import time
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
)

app = Flask(__name__)

# ── Load model ──────────────────────────────────────────────────────────────
model = joblib.load("complaint_classifier.joblib")

# ── Pre-compute evaluation metrics once at startup ──────────────────────────
df = pd.read_csv("complaint_classification_dataset_v2.csv")
X = df["text"]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

y_pred = model.predict(X_test)

LABELS = sorted(y.unique().tolist())

_accuracy   = round(accuracy_score(y_test, y_pred) * 100, 2)
_f1         = round(f1_score(y_test, y_pred, average="weighted", zero_division=0) * 100, 2)
_precision  = round(precision_score(y_test, y_pred, average="weighted", zero_division=0) * 100, 2)
_recall     = round(recall_score(y_test, y_pred, average="weighted", zero_division=0) * 100, 2)

_cm = confusion_matrix(y_test, y_pred, labels=LABELS).tolist()

_report = classification_report(y_test, y_pred, labels=LABELS,
                                output_dict=True, zero_division=0)

# Per-class F1 for the chart
_per_class_f1 = {
    label: round(_report[label]["f1-score"] * 100, 2)
    for label in LABELS
    if label in _report
}

METRICS = {
    "accuracy":      _accuracy,
    "f1":            _f1,
    "precision":     _precision,
    "recall":        _recall,
    "confusion_matrix": _cm,
    "labels":        LABELS,
    "per_class_f1":  _per_class_f1,
    "train_size":    len(X_train),
    "test_size":     len(X_test),
    "total_size":    len(df),
}


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/", methods=["GET", "POST"])
def home():
    prediction  = None
    latency_ms  = None
    confidence  = None
    complaint   = ""
    all_probs   = {}

    if request.method == "POST":
        complaint = request.form.get("complaint", "").strip()

        if complaint:
            start = time.perf_counter()
            prediction = model.predict([complaint])[0]
            latency_ms = (time.perf_counter() - start) * 1000

            # Confidence probability (Logistic Regression supports predict_proba)
            if hasattr(model, "predict_proba"):
                probs = model.predict_proba([complaint])[0]
                classes = model.classes_
                all_probs = {
                    cls: round(float(prob) * 100, 1)
                    for cls, prob in zip(classes, probs)
                }
                confidence = all_probs.get(prediction, 0.0)

    return render_template(
        "index.html",
        prediction=prediction,
        latency_ms=latency_ms,
        complaint=complaint,
        confidence=confidence,
        all_probs=all_probs,
        metrics=METRICS,
    )


@app.route("/metrics")
def metrics():
    return jsonify(METRICS)


@app.route("/classify", methods=["POST"])
def classify():
    """JSON API for AJAX classification."""
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()

    if not text:
        return jsonify({"error": "No text provided"}), 400

    start = time.perf_counter()
    prediction = model.predict([text])[0]
    latency_ms = (time.perf_counter() - start) * 1000

    all_probs = {}
    confidence = None
    if hasattr(model, "predict_proba"):
        probs = model.predict_proba([text])[0]
        classes = model.classes_
        all_probs = {
            cls: round(float(prob) * 100, 1)
            for cls, prob in zip(classes, probs)
        }
        confidence = all_probs.get(prediction, 0.0)

    return jsonify({
        "prediction": prediction,
        "confidence": confidence,
        "all_probs":  all_probs,
        "latency_ms": round(latency_ms, 2),
    })


if __name__ == "__main__":
    app.run(debug=True)