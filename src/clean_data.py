import pandas as pd

# ----------------------------------------
# 1. Read Excel file
# ----------------------------------------

input_file = "data/raw/employee_data.xlsx"

df = pd.read_excel(input_file)

print("Original data:")
print(df)


# ----------------------------------------
# 2. Remove duplicate records
# ----------------------------------------

df = df.drop_duplicates(
    subset=[
        "Name",
        "Age",
        "Gender",
        "Department",
        "Email",
        "Phone",
        "Salary",
        "Joining_Date",
        "City",
        "Status"
    ]
)


# ----------------------------------------
# 3. Clean names
# ----------------------------------------

df["Name"] = df["Name"].str.strip().str.title()


# ----------------------------------------
# 4. Clean cities
# ----------------------------------------

df["City"] = df["City"].replace({
    "HYD": "Hyderabad"
})


# ----------------------------------------
# 5. Clean emails
# ----------------------------------------

df["Email"] = df["Email"].str.strip().str.lower()


# ----------------------------------------
# 6. Validate emails
# ----------------------------------------

df["Email_Valid"] = df["Email"].str.match(
    r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    na=False
)


# ----------------------------------------
# 7. Convert Age to number
# ----------------------------------------

df["Age"] = pd.to_numeric(
    df["Age"],
    errors="coerce"
)


# ----------------------------------------
# 8. Fill missing Age
# ----------------------------------------

df["Age"] = df["Age"].fillna(
    df["Age"].median()
)


# ----------------------------------------
# 9. Convert Salary
# ----------------------------------------

df["Salary"] = pd.to_numeric(
    df["Salary"],
    errors="coerce"
)


# ----------------------------------------
# 10. Convert Joining Date
# ----------------------------------------

df["Joining_Date"] = pd.to_datetime(
    df["Joining_Date"],
    dayfirst=True,
    errors="coerce"
)


# ----------------------------------------
# 11. Clean Status
# ----------------------------------------

df["Status"] = df["Status"].str.strip().str.title()


# ----------------------------------------
# 12. Save cleaned Excel
# ----------------------------------------

output_file = "data/cleaned/employee_data_cleaned.xlsx"

df.to_excel(
    output_file,
    index=False
)


print("\n--------------------------------")
print("Cleaning completed successfully!")
print("--------------------------------")

print("\nFinal records:", len(df))

print("\nMissing values:")
print(df.isnull().sum())

print("\nInvalid emails:")
print((df["Email_Valid"] == False).sum())

print("\nCleaned file:")
print(output_file)