import pandas as pd

# Load raw data
df = pd.read_csv("data/raw/employee_data.csv")

print("Dataset:")
print(df)

print("\nShape:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())