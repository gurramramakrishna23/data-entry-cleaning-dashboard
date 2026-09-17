🧹 Data Cleaning & Quality Platform

An interactive Streamlit application for inspecting, cleaning, validating, analyzing, and exporting CSV and Excel datasets.







📌 Overview

Real-world datasets frequently contain missing values, duplicate records, inconsistent formatting, invalid email addresses, mixed data types, and unstandardized column names.

The Data Cleaning & Quality Platform provides an end-to-end workflow for turning raw datasets into more consistent, analysis-ready data through an interactive web interface.

Upload → Inspect → Detect → Clean → Analyze → Report → Export

The application includes a built-in employee dataset for demonstration and also allows users to upload their own .csv or .xlsx files.

✨ Features

📤 Dataset Input

Use the built-in demo employee dataset.

Upload custom CSV files.

Upload Excel .xlsx files.

Validate datasets before processing.

🔍 Automatic Data Inspection

Detect numeric, text, date, boolean, ID, email, and other special column types.

Display column-level data profiles.

Review row counts, column counts, missing values, and unique values.

Inspect duplicate values and dataset structure.

🛡️ Data-Quality Detection

The platform checks for common quality issues, including:

Missing values

Exact duplicate rows

Potential duplicate records

Invalid email addresses

Extra whitespace

Inconsistent or mixed data types

Formatting inconsistencies

Potential duplicates are flagged for review instead of being automatically removed.

🧹 Data Cleaning

The cleaning pipeline supports operations such as:

Column-name standardization

Duplicate-row removal

Text trimming and normalization

Numeric conversion

Date conversion

Email normalization

Boolean normalization

Categorical-value normalization

Missing-value handling

📊 Quality Measurement

Calculate a dataset quality score.

Display a quality label.

Compare original and cleaned datasets.

Review before-and-after changes in rows, columns, missing values, and duplicate records.

Visualize detected quality issues.

🗄️ SQL Analysis Workspace

The SQL workspace uses an in-memory SQLite database to analyze the selected dataset.

It provides:

SQL table preview

Automatic SQL-friendly column names

Table-schema inspection

Custom SQL query execution

Query history during the current session

Built-in SQL analysis examples

Missing-value analysis

Numeric summaries

Unique-value analysis

Duplicate-group analysis

Use the table name data when writing custom SQL queries.

📥 Export and Reporting

Export cleaned datasets for further use.

Generate data-quality reports.

Review data-quality summaries and issue details.

🖥️ Application Pages

Page

Purpose

Home

Select a demo dataset or upload a custom dataset

Data Cleaning

Inspect the dataset, detect issues, clean data, and compare results

SQL Analysis

Explore the selected dataset with SQL and SQLite

🏗️ Project Structure

data-entry-cleaning-dashboard/
│
├── dashboard/
│   ├── app.py
│   └── pages/
│       ├── 1_Data_Cleaning.py
│       └── 2_SQL_Analysis.py
│
├── src/
│   ├── clean_data.py
│   ├── data_cleaner.py
│   ├── data_inspector.py
│   ├── data_quality_report.py
│   ├── file_loader.py
│   ├── inspect_data.py
│   ├── load_to_database.py
│   ├── sql_analysis.py
│   └── ui.py
│
├── data/
│   ├── raw/
│   ├── cleaned/
│   └── employee_database.db
│
├── reports/
│   └── data_quality_report.txt
│
├── .streamlit/
│   └── config.toml
│
├── requirements.txt
└── README.md

The venv/, __pycache__/, and other local environment files should not be committed to GitHub.

⚙️ Installation

1. Clone the repository

git clone https://github.com/YOUR_USERNAME/data-entry-cleaning-dashboard.git
cd data-entry-cleaning-dashboard

Replace YOUR_USERNAME with your GitHub username.

2. Create a virtual environment

Windows PowerShell

python -m venv venv
.\venv\Scripts\Activate.ps1

macOS/Linux

python3 -m venv venv
source venv/bin/activate

3. Install dependencies

python -m pip install --upgrade pip
pip install -r requirements.txt

▶️ Run the Application

From the project root directory, run:

streamlit run dashboard/app.py

The application will normally be available at:

http://localhost:8501

If the project configuration uses another port, Streamlit will display the active local URL in the terminal.

🧪 Typical Workflow

Open the application.

Select Demo Employee Dataset or upload a CSV/XLSX file.

Review the dataset overview and automatic profile.

Inspect detected data-quality issues.

Run the cleaning workflow.

Compare the original and cleaned datasets.

Review the updated quality score.

Open the SQL Analysis page.

Run built-in or custom SQL queries.

Export the cleaned dataset or quality report.

🧰 Technology Stack

Python — application logic and data processing

Pandas — tabular data manipulation

NumPy — numerical operations

Streamlit — interactive dashboard interface

Plotly — charts and visualizations

SQLAlchemy — database interaction

SQLite — SQL analysis database engine

OpenPyXL — Excel file support

☁️ Deployment

The application can be deployed using Streamlit Community Cloud.

Typical deployment settings:

Setting

Value

Repository

Your GitHub repository

Branch

main

Main file

dashboard/app.py

Deployment Notes

Ensure requirements.txt is saved as UTF-8 text.

Do not commit virtual environments.

Local SQLite files and generated files may not persist reliably on cloud platforms.

Uploaded datasets are processed within the application session.

Avoid uploading confidential or personally identifiable data to a public deployment.

🔐 Data and Security Notes

This project is intended for learning, experimentation, and portfolio demonstrations.

Before using it with sensitive datasets:

Remove private data from demo files.

Avoid committing credentials or secrets.

Add .env files to .gitignore.

Do not expose confidential datasets in a public repository.

Review the cleaning rules before applying them to production data.

Keep backups of original datasets.

🚧 Future Improvements

Potential future enhancements include:

More configurable cleaning rules

User-selectable missing-value strategies

Advanced fuzzy-matching controls for duplicate detection

Data-quality rule customization

Authentication and user workspaces

Persistent database storage

Automated data pipelines

More export formats

Unit and integration tests

Data-quality dashboards with historical tracking

🤝 Contributing

Contributions, suggestions, and improvements are welcome.

Fork the repository.

Create a feature branch:

git checkout -b feature/your-feature

Commit your changes:

git commit -m "Add your feature"

Push the branch:

git push origin feature/your-feature

Open a pull request.

📄 License

This project is available under the MIT License.

If you use a different license, update this section and add the appropriate LICENSE file to the repository.

👤 Author

Gurram Ramakrishna

GitHub: gurramramakrishna23
