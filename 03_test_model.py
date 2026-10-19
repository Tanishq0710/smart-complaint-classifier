import joblib

# Load the trained model
model = joblib.load("complaint_classifier.joblib")

print("Smart Complaint Classifier")
print("Type 'exit' to stop.\n")

while True:
    complaint = input("Enter a complaint: ").strip()

    if complaint.lower() == "exit":
        print("Testing completed.")
        break

    if not complaint:
        print("Please enter a complaint.\n")
        continue

    # Predict the category
    prediction = model.predict([complaint])[0]

    # Get the model's probability estimates
    probabilities = model.predict_proba([complaint])[0]
    confidence = max(probabilities) * 100

    print(f"Predicted category: {prediction}")
    print(f"Model confidence estimate: {confidence:.2f}%")
    print("-" * 40)
