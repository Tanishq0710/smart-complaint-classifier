import joblib

model = joblib.load("complaint_classifier.joblib")

# Manually written examples with varied phrasing.
# These are a small diagnostic set, not a statistically representative test set.
test_cases = [
    ("Money was deducted two times for one purchase.", "Billing"),
    ("The courier says delivered but nothing came to my house.", "Delivery"),
    ("Every time I open the app it shuts down immediately.", "Technical"),
    ("I have sent three emails and customer care has ignored all of them.", "Service"),
    ("I forgot my password and the recovery code never reaches me.", "Account"),
    ("Do you have any student discounts available?", "Other"),
    ("My invoice has an extra fee that I was never told about.", "Billing"),
    ("The parcel is still stuck in transit after a week.", "Delivery"),
    ("I cannot save changes to my profile.", "Account"),
    ("Nobody from support called me back as promised.", "Service"),
    ("The website keeps showing a blank screen.", "Technical"),
    ("Can you send me your product catalogue?", "Other"),
    ("Why did you take payment after I cancelled the order?", "Billing"),
    ("The verification code expires before I receive it.", "Account"),
    ("The box arrived broken and one item is missing.", "Delivery"),
    ("Your agent kept transferring me to different departments.", "Service"),
    ("The page gives an error when I try to upload a document.", "Technical"),
    ("Where can I find your holiday opening hours?", "Other"),
]

correct = 0

print("\n--- Unseen-Style Complaint Test ---\n")

for complaint, expected in test_cases:
    predicted = model.predict([complaint])[0]
    result = "CORRECT" if predicted == expected else "INCORRECT"

    if predicted == expected:
        correct += 1

    print(f"Complaint: {complaint}")
    print(f"Expected: {expected} | Predicted: {predicted} | {result}")
    print("-" * 60)

accuracy = correct / len(test_cases) * 100

print(f"\nCorrect predictions: {correct}/{len(test_cases)}")
print(f"Diagnostic accuracy: {accuracy:.2f}%")
print("This small test is for diagnosis, not a reliable real-world accuracy estimate.")
