import joblib

# Load the trained model
model = joblib.load("complaint_classifier.joblib")

# Test complaint
complaint = "My account was charged twice for the same transaction."

# Predict category
prediction = model.predict([complaint])[0]

# Get probability scores
probabilities = model.predict_proba([complaint])[0]
categories = model.classes_

# Sort categories from highest to lowest probability
ranked_results = sorted(
    zip(categories, probabilities),
    key=lambda item: item[1],
    reverse=True
)

print("\n========== COMPLAINT DIAGNOSTICS ==========")
print(f"\nComplaint: {complaint}")
print(f"Predicted category: {prediction}")

print("\nProbability for each category:")

for category, probability in ranked_results:
    print(f"{category:12s}: {probability * 100:.2f}%")

print("\n===========================================")
