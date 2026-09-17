from pathlib import Path
import sys

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_inspector import (
    inspect_dataset,
    detect_data_quality_issues,
    detect_duplicate_groups,
)


def calculate_quality_score(df):
    """
    Calculate a simple 0-100 data quality score.

    Factors:
    - Missing values
    - Exact duplicate rows
    - Invalid emails
    """

    if df is None or df.empty:
        return 0

    total_cells = len(df) * len(df.columns)

    if total_cells == 0:
        return 0

    # Missing values
    missing_values = int(
        df.isnull().sum().sum()
    )

    missing_rate = (
        missing_values / total_cells
    )

    # Exact duplicates
    duplicate_rows = int(
        df.duplicated().sum()
    )

    duplicate_rate = (
        duplicate_rows / len(df)
    )

    # Invalid emails
    invalid_email_count = 0
    email_count = 0

    email_pattern = (
        r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )

    for column in df.columns:

        if "email" not in str(column).lower():
            continue

        values = df[column].dropna().astype(str)

        email_count += len(values)

        if values.empty:
            continue

        valid = values.str.match(
            email_pattern,
            na=False,
        )

        invalid_email_count += int(
            (~valid).sum()
        )

    if email_count > 0:
        email_error_rate = (
            invalid_email_count
            / email_count
        )
    else:
        email_error_rate = 0

    score = 100

    score -= min(
        missing_rate * 100,
        40,
    )

    score -= min(
        duplicate_rate * 100,
        30,
    )

    score -= min(
        email_error_rate * 100,
        30,
    )

    return max(
        0,
        min(
            100,
            round(score),
        ),
    )


def get_quality_label(score):

    if score >= 90:
        return "Excellent"

    if score >= 75:
        return "Good"

    if score >= 50:
        return "Needs Improvement"

    return "Poor"


def create_dataset_summary(df):

    return {
        "rows": len(df),
        "columns": len(df.columns),
        "missing_values": int(
            df.isnull().sum().sum()
        ),
        "duplicate_rows": int(
            df.duplicated().sum()
        ),
        "numeric_columns": len(
            df.select_dtypes(
                include="number"
            ).columns
        ),
        "text_columns": len(
            df.select_dtypes(
                include=[
                    "object",
                    "string",
                ]
            ).columns
        ),
    }


def create_missing_value_report(df):

    rows = []

    for column in df.columns:

        missing = int(
            df[column].isnull().sum()
        )

        total = len(df)

        percentage = (
            missing / total * 100
            if total > 0
            else 0
        )

        rows.append(
            {
                "Column": str(column),
                "Missing Values": missing,
                "Total Values": total,
                "Missing %": round(
                    percentage,
                    2,
                ),
            }
        )

    return pd.DataFrame(rows)


def create_duplicate_report(df):

    exact_duplicates = int(
        df.duplicated().sum()
    )

    potential_duplicates = (
        detect_duplicate_groups(df)
    )

    potential_count = (
        len(potential_duplicates)
        if not potential_duplicates.empty
        else 0
    )

    return {
        "exact_duplicates": exact_duplicates,
        "potential_duplicate_rows": potential_count,
        "potential_duplicate_groups": (
            (
                potential_duplicates[
                    "Duplicate Group"
                ].nunique()
            )
            if not potential_duplicates.empty
            and "Duplicate Group"
            in potential_duplicates.columns
            else 0
        ),
    }


def create_numeric_report(df):

    numeric_columns = (
        df.select_dtypes(
            include="number"
        ).columns
    )

    rows = []

    for column in numeric_columns:

        series = df[column]

        rows.append(
            {
                "Column": str(column),
                "Minimum": series.min(),
                "Maximum": series.max(),
                "Mean": round(
                    series.mean(),
                    2,
                ),
                "Median": round(
                    series.median(),
                    2,
                ),
                "Standard Deviation": round(
                    series.std(),
                    2,
                ),
            }
        )

    return pd.DataFrame(rows)


def create_categorical_report(df):

    rows = []

    categorical_columns = (
        df.select_dtypes(
            include=[
                "object",
                "string",
                "category",
            ]
        ).columns
    )

    for column in categorical_columns:

        series = df[column]

        rows.append(
            {
                "Column": str(column),
                "Unique Values": int(
                    series.nunique(
                        dropna=True
                    )
                ),
                "Most Common Value": (
                    series.mode(
                        dropna=True
                    ).iloc[0]
                    if not series.mode(
                        dropna=True
                    ).empty
                    else "N/A"
                ),
            }
        )

    return pd.DataFrame(rows)


def create_issue_report(df):

    issues = detect_data_quality_issues(
        df
    )

    if not issues:
        return pd.DataFrame(
            columns=[
                "Issue",
                "Column",
                "Count",
                "Details",
            ]
        )

    rows = []

    for issue in issues:

        rows.append(
            {
                "Issue": issue.get(
                    "issue",
                    "",
                ),
                "Column": issue.get(
                    "column",
                    "",
                ),
                "Count": issue.get(
                    "count",
                    0,
                ),
                "Details": issue.get(
                    "details",
                    "",
                ),
            }
        )

    return pd.DataFrame(rows)


def generate_report(
    df,
    dataset_name="Dataset",
    cleaning_log=None,
    cleaned_df=None,
):
    """
    Generate a complete generic data-quality report.

    Parameters
    ----------
    df:
        Original dataset.

    dataset_name:
        Name of the dataset.

    cleaning_log:
        Optional list of cleaning operations.

    cleaned_df:
        Optional cleaned dataset.

    Returns
    -------
    str
        Complete text report.
    """

    if df is None or df.empty:
        return (
            "DATA QUALITY REPORT\n"
            "===================\n\n"
            "Dataset is empty or unavailable.\n"
        )

    summary = create_dataset_summary(
        df
    )

    quality_score = calculate_quality_score(
        df
    )

    quality_label = get_quality_label(
        quality_score
    )

    profile = inspect_dataset(df)

    missing_report = (
        create_missing_value_report(df)
    )

    duplicate_report = (
        create_duplicate_report(df)
    )

    numeric_report = (
        create_numeric_report(df)
    )

    categorical_report = (
        create_categorical_report(df)
    )

    issue_report = (
        create_issue_report(df)
    )

    lines = []

    # ==================================================
    # HEADER
    # ==================================================

    lines.append(
        "=" * 70
    )

    lines.append(
        "              DATA QUALITY REPORT"
    )

    lines.append(
        "=" * 70
    )

    lines.append("")

    lines.append(
        f"Dataset: {dataset_name}"
    )

    lines.append(
        f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )

    lines.append("")

    # ==================================================
    # QUALITY SCORE
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "1. DATA QUALITY SCORE"
    )

    lines.append(
        "-" * 70
    )

    lines.append(
        f"Score : {quality_score}/100"
    )

    lines.append(
        f"Status: {quality_label}"
    )

    lines.append("")

    # ==================================================
    # DATASET SUMMARY
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "2. DATASET SUMMARY"
    )

    lines.append(
        "-" * 70
    )

    lines.append(
        f"Rows             : {summary['rows']:,}"
    )

    lines.append(
        f"Columns          : {summary['columns']:,}"
    )

    lines.append(
        f"Missing Values   : {summary['missing_values']:,}"
    )

    lines.append(
        f"Duplicate Rows   : {summary['duplicate_rows']:,}"
    )

    lines.append(
        f"Numeric Columns  : {summary['numeric_columns']:,}"
    )

    lines.append(
        f"Text Columns     : {summary['text_columns']:,}"
    )

    lines.append("")

    # ==================================================
    # COLUMN PROFILE
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "3. COLUMN PROFILE"
    )

    lines.append(
        "-" * 70
    )

    if not profile.empty:

        for _, row in profile.iterrows():

            lines.append(
                f"""
Column          : {row['Column']}
Data Type       : {row['Data Type']}
Detected Type   : {row['Detected Type']}
Special Type    : {row['Special Type'] or 'None'}
Total Values    : {row['Total Values']}
Missing Values  : {row['Missing Values']}
Unique Values   : {row['Unique Values']}
Missing %       : {row['Missing %']}%
"""
            )

    # ==================================================
    # QUALITY ISSUES
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "4. DETECTED DATA QUALITY ISSUES"
    )

    lines.append(
        "-" * 70
    )

    if issue_report.empty:

        lines.append(
            "No common data-quality issues detected."
        )

    else:

        for _, row in issue_report.iterrows():

            lines.append(
                f"• {row['Issue']}"
            )

            lines.append(
                f"  Column : {row['Column']}"
            )

            lines.append(
                f"  Count  : {row['Count']}"
            )

            lines.append(
                f"  Details: {row['Details']}"
            )

            lines.append("")

    # ==================================================
    # MISSING VALUES
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "5. MISSING VALUE ANALYSIS"
    )

    lines.append(
        "-" * 70
    )

    for _, row in missing_report.iterrows():

        lines.append(
            f"{row['Column']}: "
            f"{row['Missing Values']} missing "
            f"({row['Missing %']}%)"
        )

    # ==================================================
    # DUPLICATES
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "6. DUPLICATE ANALYSIS"
    )

    lines.append(
        "-" * 70
    )

    lines.append(
        f"Exact duplicate rows       : "
        f"{duplicate_report['exact_duplicates']}"
    )

    lines.append(
        f"Potential duplicate rows   : "
        f"{duplicate_report['potential_duplicate_rows']}"
    )

    lines.append(
        f"Potential duplicate groups : "
        f"{duplicate_report['potential_duplicate_groups']}"
    )

    lines.append("")

    lines.append(
        "Note: Potential duplicates are flagged "
        "for review and are not automatically deleted."
    )

    # ==================================================
    # NUMERIC ANALYSIS
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "7. NUMERIC DATA ANALYSIS"
    )

    lines.append(
        "-" * 70
    )

    if numeric_report.empty:

        lines.append(
            "No numeric columns detected."
        )

    else:

        for _, row in numeric_report.iterrows():

            lines.append(
                f"""
Column             : {row['Column']}
Minimum            : {row['Minimum']}
Maximum            : {row['Maximum']}
Mean               : {row['Mean']}
Median             : {row['Median']}
Standard Deviation : {row['Standard Deviation']}
"""
            )

    # ==================================================
    # CATEGORICAL ANALYSIS
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "8. CATEGORICAL DATA ANALYSIS"
    )

    lines.append(
        "-" * 70
    )

    if categorical_report.empty:

        lines.append(
            "No categorical columns detected."
        )

    else:

        for _, row in categorical_report.iterrows():

            lines.append(
                f"Column: {row['Column']}"
            )

            lines.append(
                f"Unique Values: {row['Unique Values']}"
            )

            lines.append(
                f"Most Common Value: "
                f"{row['Most Common Value']}"
            )

            lines.append("")

    # ==================================================
    # CLEANING RESULTS
    # ==================================================

    if cleaned_df is not None:

        lines.append(
            "-" * 70
        )

        lines.append(
            "9. CLEANING RESULTS"
        )

        lines.append(
            "-" * 70
        )

        before_rows = len(df)

        after_rows = len(
            cleaned_df
        )

        before_missing = int(
            df.isnull().sum().sum()
        )

        after_missing = int(
            cleaned_df.isnull().sum().sum()
        )

        before_duplicates = int(
            df.duplicated().sum()
        )

        after_duplicates = int(
            cleaned_df.duplicated().sum()
        )

        before_quality = (
            calculate_quality_score(df)
        )

        after_quality = (
            calculate_quality_score(
                cleaned_df
            )
        )

        lines.append(
            f"Rows before cleaning       : {before_rows}"
        )

        lines.append(
            f"Rows after cleaning        : {after_rows}"
        )

        lines.append(
            f"Missing before cleaning    : {before_missing}"
        )

        lines.append(
            f"Missing after cleaning     : {after_missing}"
        )

        lines.append(
            f"Duplicates before cleaning : {before_duplicates}"
        )

        lines.append(
            f"Duplicates after cleaning  : {after_duplicates}"
        )

        lines.append(
            f"Quality before cleaning    : {before_quality}/100"
        )

        lines.append(
            f"Quality after cleaning     : {after_quality}/100"
        )

        lines.append("")

        # ----------------------------------------------
        # Cleaning log
        # ----------------------------------------------

        lines.append(
            "Cleaning Operations:"
        )

        if cleaning_log:

            for operation in cleaning_log:

                operation_name = operation.get(
                    "Operation",
                    "Unknown",
                )

                details = operation.get(
                    "Details",
                    "",
                )

                lines.append(
                    f"• {operation_name}: "
                    f"{details}"
                )

        else:

            lines.append(
                "No cleaning operations recorded."
            )

    # ==================================================
    # FINAL RECOMMENDATIONS
    # ==================================================

    lines.append(
        "-" * 70
    )

    lines.append(
        "10. RECOMMENDATIONS"
    )

    lines.append(
        "-" * 70
    )

    if summary["missing_values"] > 0:

        lines.append(
            "• Review and handle missing values."
        )

    if summary["duplicate_rows"] > 0:

        lines.append(
            "• Review exact duplicate records."
        )

    if (
        duplicate_report[
            "potential_duplicate_rows"
        ] > 0
    ):

        lines.append(
            "• Review potential duplicate records "
            "before deleting them."
        )

    invalid_email_count = 0

    for column in df.columns:

        if "email" not in str(column).lower():
            continue

        values = df[column].dropna().astype(str)

        if values.empty:
            continue

        valid = values.str.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            na=False,
        )

        invalid_email_count += int(
            (~valid).sum()
        )

    if invalid_email_count > 0:

        lines.append(
            "• Review invalid email addresses."
        )

    if not lines:

        lines.append(
            "No recommendations available."
        )

    # ==================================================
    # FOOTER
    # ==================================================

    lines.append("")

    lines.append(
        "=" * 70
    )

    lines.append(
        "                 END OF REPORT"
    )

    lines.append(
        "=" * 70
    )

    return "\n".join(lines)


def save_report(
    df,
    output_file,
    dataset_name="Dataset",
    cleaning_log=None,
    cleaned_df=None,
):
    """
    Generate and save the report to a text file.
    """

    report = generate_report(
        df=df,
        dataset_name=dataset_name,
        cleaning_log=cleaning_log,
        cleaned_df=cleaned_df,
    )

    output_path = Path(output_file)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        report,
        encoding="utf-8",
    )

    return output_path


def main():

    input_file = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / "employee_data.xlsx"
    )

    output_file = (
        PROJECT_ROOT
        / "reports"
        / "data_quality_report.txt"
    )

    if not input_file.exists():

        print(
            f"Dataset not found:\n{input_file}"
        )

        return

    df = pd.read_excel(
        input_file
    )

    report_path = save_report(
        df=df,
        output_file=output_file,
        dataset_name=input_file.name,
    )

    print(
        "\n" + "=" * 60
    )

    print(
        "       DATA QUALITY REPORT GENERATED"
    )

    print(
        "=" * 60
    )

    print(
        f"\nDataset : {input_file}"
    )

    print(
        f"Report  : {report_path}"
    )

    print(
        f"Rows    : {len(df)}"
    )

    print(
        f"Columns : {len(df.columns)}"
    )


if __name__ == "__main__":
    main()