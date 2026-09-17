# 🧹 Data Cleaning & Quality Platform

A Streamlit-based data cleaning and quality analysis platform that transforms raw CSV or Excel datasets into cleaner, analysis-ready datasets.

The project simulates a practical data workflow used by Data Analysts, Data Scientists, and Data Engineers:

**Upload → Inspect → Detect → Clean → Analyze → Report → Export**

---

## 📌 Project Overview

Real-world datasets often contain problems such as:

- Missing values
- Duplicate records
- Potential duplicate records
- Invalid email addresses
- Extra whitespace
- Inconsistent categorical values
- Incorrect or mixed data types
- Inconsistent date formats
- Unstandardized column names

Manually identifying and fixing these problems can be time-consuming.

This project provides a reusable data-quality workflow that automatically inspects a dataset, detects common quality issues, performs common cleaning operations, calculates a quality score, provides analysis tools, and allows the cleaned data to be exported.

The application includes a built-in employee dataset for demonstration and also supports user-uploaded CSV and Excel files.

---

## 🎯 Project Goals

The main goals of this project are to:

1. Build a reusable data-cleaning pipeline.
2. Automatically inspect unknown datasets.
3. Detect common data-quality problems.
4. Clean common formatting and type issues.
5. Compare data quality before and after cleaning.
6. Provide SQL-based dataset analysis.
7. Generate data-quality reports.
8. Export cleaned datasets.
9. Demonstrate an end-to-end data workflow using Python, Pandas, SQL, and Streamlit.

---

# 🚀 Features

## 📤 1. Dataset Upload

The application supports:

- CSV files
- Excel `.xlsx` files

Users can either:

- Use the built-in Demo Employee Dataset
- Upload their own dataset

The application validates the uploaded dataset before processing it.

Supported formats are explicitly handled by the project's file loader. 

---

## 🔍 2. Automatic Data Inspection

The data inspector automatically profiles dataset columns.

It identifies:

- Numeric columns
- Text columns
- Date columns
- Email columns
- Boolean columns
- ID columns
- Missing values
- Unique values
- Duplicate values
- Special column types

The platform generates a column-level data profile to help understand the structure and quality of the dataset.

---

## 🛡️ 3. Data Quality Detection

The platform detects several common data-quality problems:

### Missing Values

Identifies null or missing cells throughout the dataset.

### Duplicate Rows

Detects exact duplicate rows.

### Potential Duplicates

The system can identify records that may represent the same entity even when they are not exact duplicates.

Potential duplicates are flagged for review rather than automatically deleted.

### Invalid Emails

Email columns are checked using email-format validation.

### Extra Whitespace

Text values containing unnecessary leading or trailing whitespace can be detected.

---

# 🧹 4. Automatic Data Cleaning

The generic cleaning engine performs several cleaning operations.

### Column Name Standardization

Column names are standardized using letters, numbers, and underscores.

For example:

```text
Employee Name