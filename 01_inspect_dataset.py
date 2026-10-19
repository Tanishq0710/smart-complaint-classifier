import pandas as pd

# Load the dataset
df = pd.read_csv("complaint_classification_dataset.csv")

# Display the first five complaints
print("\n--- First 5 Complaints ---")
print(df.head())

# Display dataset information
print("\n--- Dataset Information ---")
df.info()

# Count examples in each category
print("\n--- Category Distribution ---")
print(df["label"].value_counts())

# Check for missing values
print("\n--- Missing Values ---")
print(df.isnull().sum())

# Check for duplicate complaints
print("\n--- Duplicate Complaints ---")
print(df.duplicated(subset=["text"]).sum())

# Display total number of examples
print("\n--- Dataset Shape ---")
print(f"Rows: {df.shape[0]}")
print(f"Columns: {df.shape[1]}")