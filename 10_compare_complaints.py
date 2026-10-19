import joblib

model = joblib.load("complaint_classifier.joblib")

test_complaints = [
    ("Billing", "I was charged twice for the same transaction."),
    ("Billing", "My refund has not arrived in my bank account."),
    ("Billing", "The invoice contains an incorrect amount."),
    ("Billing", "I was charged after cancelling my subscription."),
    ("Billing", "My payment went through but my balance still shows unpaid."),
    ("Account", "I cannot log into my account even with the correct password."),
    ("Account", "I cannot change the phone number on my profile."),
    ("Account", "My account has been locked and I cannot access it."),
    ("Account", "The verification code never arrives."),
    ("Account", "My profile changes are not being saved."),
]

print("\n========== MODEL COMPARISON ==========\n")

correct = 0

for expected, complaint in test_complaints:
    prediction = model.predict([complaint])[0]
    probabilities = model.predict_proba([complaint])[0]
    confidence = max(probabilities) * 100

    if prediction == expected:
        status = "PASS"
        correct += 1
    else:
        status = "CHECK"

    print(f"Complaint: {complaint}")
    print(f"Expected: {expected}")
    print(f"Predicted: {prediction}")
    print(f"Confidence: {confidence:.2f}%")
    print(f"Result: {status}")
    print("-" * 50)

print(f"\nCorrect predictions: {correct}/{len(test_complaints)}")