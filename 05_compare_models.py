import pandas as pd

from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.naive_bayes import MultinomialNB

# Load the dataset
df = pd.read_csv("complaint_classification_dataset_v2.csv")
X = df["text"]
y = df["label"]

# Use the same folds for a fair comparison
cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

models = {
    "Logistic Regression": LogisticRegression(max_iter=2000, C=1.0),
    "Linear SVM": LinearSVC(C=1.0),
    "Multinomial Naive Bayes": MultinomialNB(alpha=0.5),
}

results = []

print("\nComparing models using 5-fold cross-validation...\n")

for name, classifier in models.items():
    pipeline = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
                max_features=10000,
                sublinear_tf=True
            )
        ),
        ("classifier", classifier)
    ])

    scores = cross_val_score(
        pipeline,
        X,
        y,
        cv=cv,
        scoring="accuracy"
    )

    mean_score = scores.mean()
    std_score = scores.std()

    results.append({
        "Model": name,
        "Mean Accuracy (%)": round(mean_score * 100, 2),
        "Standard Deviation (%)": round(std_score * 100, 2)
    })

    print(f"{name}")
    print(f"  Fold accuracies: {[round(s * 100, 2) for s in scores]}")
    print(f"  Mean accuracy:   {mean_score * 100:.2f}%")
    print(f"  Std. deviation:  {std_score * 100:.2f}%\n")

results_df = pd.DataFrame(results)
print("--- Comparison Summary ---")
print(results_df.to_string(index=False))
