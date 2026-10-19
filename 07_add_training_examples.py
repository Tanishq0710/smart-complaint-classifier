
import pandas as pd

# Load your existing dataset
file_path = "complaint_classification_dataset_v2.csv"
df = pd.read_csv(file_path)

# Add new examples for the three categories
new_examples = [
    # Billing
    ("My account was charged twice for the same transaction.", "Billing"),
    ("The payment was deducted two times from my bank account.", "Billing"),
    ("I see two charges for one order on my statement.", "Billing"),
    ("I was billed twice even though I placed only one order.", "Billing"),

    # Account
    ("My login verification code expires before it arrives.", "Account"),
    ("I cannot verify my account because the OTP arrives too late.", "Account"),
    ("The security code is already expired when I receive it.", "Account"),
    ("I never receive the code needed to verify my login.", "Account"),

    # Service
    ("Customer support keeps transferring me to other departments.", "Service"),
    ("Every support agent sends me to someone else.", "Service"),
    ("I have been passed between departments without a solution.", "Service"),
    ("The helpdesk keeps forwarding my complaint instead of resolving it.", "Service"),
]

# Create a DataFrame from the new examples
new_df = pd.DataFrame(new_examples, columns=["text", "label"])

# Avoid adding duplicate complaint text
existing_texts = set(df["text"].astype(str).str.strip().str.lower())
new_df = new_df[
    ~new_df["text"].str.strip().str.lower().isin(existing_texts)
]

# Combine and save the dataset
df = pd.concat([df, new_df], ignore_index=True)
df.to_csv(file_path, index=False)

print("New examples added successfully!")
print(f"Examples added: {len(new_df)}")
print(f"Total dataset rows: {len(df)}")
print("\nExamples per category:")
print(df["label"].value_counts())

