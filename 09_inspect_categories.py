import pandas as pd

# Load dataset
df = pd.read_csv("complaint_classification_dataset_v2.csv")

# Show examples from Billing and Account
for category in ["Billing", "Account"]:
    print(f"\n{'=' * 20} {category} {'=' * 20}")

    examples = df[df["label"] == category]["text"]

    for i, text in enumerate(examples.head(15), start=1):
        print(f"{i}. {text}")
