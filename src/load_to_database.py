import pandas as pd
from sqlalchemy import create_engine


# ========================================
# 1. Read Cleaned Excel File
# ========================================

input_file = "data/cleaned/employee_data_cleaned.xlsx"

df = pd.read_excel(input_file)

print("Cleaned data loaded successfully.")
print("Records:", len(df))


# ========================================
# 2. Create SQLite Database
# ========================================

database_file = "data/employee_database.db"

engine = create_engine(
    f"sqlite:///{database_file}"
)


# ========================================
# 3. Load Data into SQL Table
# ========================================

df.to_sql(
    "employees",
    engine,
    if_exists="replace",
    index=False
)


# ========================================
# 4. Confirmation
# ========================================

print("\n" + "=" * 50)
print("       DATABASE LOAD COMPLETED")
print("=" * 50)

print("\nDatabase:")
print(database_file)

print("\nTable:")
print("employees")

print("\nRecords loaded:", len(df))

print("\nColumns:")
print(list(df.columns))