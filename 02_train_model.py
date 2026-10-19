import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# 1. Load the dataset
df = pd.read_csv("complaint_classification_dataset_v2.csv")

X = df["text"]
y = df["label"]

# 2. Split into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Dataset split completed.")
print(f"Training examples: {len(X_train)}")
print(f"Testing examples: {len(X_test)}")

# 3. Create the NLP classification pipeline
model = Pipeline([
    (
        "tfidf",
        TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            max_features=5000
        )
    ),
    (
        "classifier",
        LogisticRegression(
            max_iter=1000,
            random_state=42
        )
    )
])

# 4. Train the model
print("\nTraining the model...")
model.fit(X_train, y_train)

print("Training completed.")

# 5. Evaluate the model on unseen test examples
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)

print("\n--- Model Evaluation ---")
print(f"Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)")

print("\n--- Classification Report ---")
print(classification_report(y_test, y_pred, zero_division=0))

print("\n--- Confusion Matrix ---")
labels = sorted(y.unique())

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=labels
)

print("Category order:", labels)
print(cm)

# 6. Save the trained model
joblib.dump(model, "complaint_classifier.joblib")

print("\nModel saved as complaint_classifier.joblib")
