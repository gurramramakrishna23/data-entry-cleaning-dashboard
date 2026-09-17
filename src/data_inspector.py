import re

import pandas as pd


# ============================================================
# CONSTANTS
# ============================================================

EMAIL_PATTERN = (
    r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
)


# ============================================================
# COLUMN TYPE DETECTION
# ============================================================

def detect_column_type(series):
    """
    Automatically detect the general data type of a column.
    """

    if pd.api.types.is_bool_dtype(series):
        return "Boolean"

    if pd.api.types.is_numeric_dtype(series):
        return "Numeric"

    if pd.api.types.is_datetime64_any_dtype(series):
        return "Date"

    non_null = series.dropna()

    if non_null.empty:
        return "Unknown"

    sample = (
        non_null
        .astype(str)
        .str.strip()
    )

    # --------------------------------------------------------
    # EMAIL DETECTION
    # --------------------------------------------------------

    email_ratio = (
        sample
        .str.match(
            EMAIL_PATTERN,
            na=False,
        )
        .mean()
    )

    if email_ratio >= 0.70:
        return "Email"

    # --------------------------------------------------------
    # PHONE DETECTION
    # --------------------------------------------------------

    phone_like = (
        sample
        .str.replace(
            r"[\s()+\-]",
            "",
            regex=True,
        )
    )

    phone_ratio = (
        phone_like
        .str.match(
            r"^\d{7,15}$",
            na=False,
        )
        .mean()
    )

    if phone_ratio >= 0.70:
        return "Phone"

    # --------------------------------------------------------
    # BOOLEAN DETECTION
    # --------------------------------------------------------

    normalized_values = set(
        sample
        .str.lower()
        .unique()
    )

    boolean_values = {
        "true",
        "false",
        "yes",
        "no",
        "y",
        "n",
        "1",
        "0",
    }

    if (
        normalized_values
        and normalized_values.issubset(
            boolean_values
        )
    ):
        return "Boolean"

    # --------------------------------------------------------
    # DATE DETECTION
    # --------------------------------------------------------

    try:

        converted = pd.to_datetime(
            sample,
            errors="coerce",
            dayfirst=True,
            format="mixed",
        )

        date_ratio = (
            converted.notna().mean()
        )

        if date_ratio >= 0.80:
            return "Date"

    except Exception:
        pass

    # --------------------------------------------------------
    # TEXT
    # --------------------------------------------------------

    return "Text"


# ============================================================
# SPECIAL COLUMN DETECTION
# ============================================================

def detect_special_column(
    column_name,
    series,
):
    """
    Detect special-purpose columns using their names.
    """

    name = (
        str(column_name)
        .lower()
        .strip()
    )

    # --------------------------------------------------------
    # EMAIL
    # --------------------------------------------------------

    if (
        "email" in name
        or "e-mail" in name
    ):
        return "Email"

    # --------------------------------------------------------
    # PHONE
    # --------------------------------------------------------

    if (
        "phone" in name
        or "mobile" in name
        or "contact" in name
    ):
        return "Phone"

    # --------------------------------------------------------
    # ID
    # --------------------------------------------------------

    if (
        name == "id"
        or name.endswith("_id")
        or name.endswith("id")
        or "identifier" in name
    ):
        return "ID"

    # --------------------------------------------------------
    # DATE
    # --------------------------------------------------------

    if (
        "date" in name
        or "time" in name
        or "dob" in name
    ):
        return "Date"

    return ""


# ============================================================
# DATASET INSPECTION
# ============================================================

def inspect_dataset(df):
    """
    Create a detailed profile for every dataset column.
    """

    profile = []

    for column in df.columns:

        series = df[column]

        missing = int(
            series.isnull().sum()
        )

        non_null_count = int(
            series.notna().sum()
        )

        unique_count = int(
            series.nunique(
                dropna=True
            )
        )

        duplicate_count = int(
            len(series)
            - unique_count
            - missing
        )

        column_type = (
            detect_column_type(
                series
            )
        )

        special_type = (
            detect_special_column(
                column,
                series,
            )
        )

        profile.append(
            {
                "Column": str(column),
                "Data Type": str(
                    series.dtype
                ),
                "Detected Type": column_type,
                "Special Type": special_type,
                "Total Values": len(series),
                "Non-Null Values": non_null_count,
                "Missing Values": missing,
                "Unique Values": unique_count,
                "Duplicate Values": max(
                    0,
                    duplicate_count,
                ),
                "Missing %": round(
                    (
                        missing
                        / len(series)
                        * 100
                        if len(series) > 0
                        else 0
                    ),
                    2,
                ),
            }
        )

    return pd.DataFrame(
        profile
    )


# ============================================================
# COLUMN PROFILE ALIAS
# ============================================================

def get_column_profile(df):
    """
    Return the dataset column profile.
    """

    return inspect_dataset(df)


# ============================================================
# INVALID EMAIL DETECTION
# ============================================================

def detect_invalid_emails(df):
    """
    Find invalid email values.
    """

    issues = []

    for column in df.columns:

        if "email" not in str(
            column
        ).lower():

            continue

        for index, value in (
            df[column].items()
        ):

            if pd.isna(value):
                continue

            value_string = (
                str(value).strip()
            )

            if not re.match(
                EMAIL_PATTERN,
                value_string,
            ):

                issues.append(
                    {
                        "Row": index + 1,
                        "Column": column,
                        "Value": value_string,
                    }
                )

    return issues


# ============================================================
# EXTRA WHITESPACE DETECTION
# ============================================================

def detect_extra_whitespace(df):
    """
    Find text values with leading/trailing whitespace.
    """

    issues = []

    for column in df.columns:

        if not (
            pd.api.types.is_object_dtype(
                df[column]
            )
            or pd.api.types.is_string_dtype(
                df[column]
            )
        ):

            continue

        for index, value in (
            df[column].items()
        ):

            if not isinstance(
                value,
                str,
            ):

                continue

            if value != value.strip():

                issues.append(
                    {
                        "Row": index + 1,
                        "Column": column,
                        "Value": value,
                    }
                )

    return issues


# ============================================================
# POTENTIAL DUPLICATE DETECTION
# ============================================================

def detect_duplicate_groups(df):
    """
    Detect potential duplicate records.

    Identifier columns such as ID or Employee_ID are ignored.
    """

    if (
        df.empty
        or len(df.columns) < 2
    ):
        return pd.DataFrame()

    candidate_columns = []

    for column in df.columns:

        special_type = (
            detect_special_column(
                column,
                df[column],
            )
        )

        column_name = (
            str(column).lower()
        )

        is_identifier = (
            special_type == "ID"
            or column_name == "id"
            or column_name.endswith("_id")
            or column_name.endswith("id")
            or "identifier" in column_name
        )

        if not is_identifier:

            candidate_columns.append(
                column
            )

    if not candidate_columns:
        return pd.DataFrame()

    working = df[
        candidate_columns
    ].copy()

    for column in working.columns:

        if (
            pd.api.types.is_object_dtype(
                working[column]
            )
            or pd.api.types.is_string_dtype(
                working[column]
            )
        ):

            working[column] = (
                working[column]
                .astype("string")
                .str.strip()
                .str.lower()
            )

    duplicate_mask = (
        working.duplicated(
            keep=False
        )
    )

    if not duplicate_mask.any():

        return pd.DataFrame()

    duplicate_rows = df.loc[
        duplicate_mask
    ].copy()

    duplicate_working = (
        working.loc[
            duplicate_mask
        ].copy()
    )

    duplicate_working[
        "_duplicate_group"
    ] = (
        duplicate_working
        .astype("string")
        .fillna("<MISSING>")
        .astype(str)
        .agg(
            " | ".join,
            axis=1,
        )
    )

    duplicate_rows[
        "_duplicate_group"
    ] = (
        duplicate_working[
            "_duplicate_group"
        ]
    )

    group_sizes = (
        duplicate_rows[
            "_duplicate_group"
        ]
        .value_counts()
    )

    duplicate_rows[
        "Duplicate Group"
    ] = (
        duplicate_rows[
            "_duplicate_group"
        ]
        .map(group_sizes)
    )

    duplicate_rows[
        "Compared Columns"
    ] = ", ".join(
        map(
            str,
            candidate_columns,
        )
    )

    duplicate_rows = (
        duplicate_rows.drop(
            columns=[
                "_duplicate_group"
            ]
        )
    )

    return duplicate_rows


# ============================================================
# DATA QUALITY ISSUES
# ============================================================

def detect_data_quality_issues(df):
    """
    Detect common data-quality problems.
    """

    issues = []

    # --------------------------------------------------------
    # MISSING VALUES
    # --------------------------------------------------------

    for column in df.columns:

        missing_count = int(
            df[column]
            .isnull()
            .sum()
        )

        if missing_count > 0:

            issues.append(
                {
                    "issue": "Missing Values",
                    "column": column,
                    "count": missing_count,
                    "details": (
                        f"{missing_count} missing "
                        "value(s) found."
                    ),
                }
            )

    # --------------------------------------------------------
    # EXACT DUPLICATES
    # --------------------------------------------------------

    duplicate_count = int(
        df.duplicated().sum()
    )

    if duplicate_count > 0:

        issues.append(
            {
                "issue": "Duplicate Rows",
                "column": "All Columns",
                "count": duplicate_count,
                "details": (
                    f"{duplicate_count} completely "
                    "duplicate row(s) found."
                ),
            }
        )

    # --------------------------------------------------------
    # POTENTIAL DUPLICATES
    # --------------------------------------------------------

    potential_duplicates = (
        detect_duplicate_groups(df)
    )

    if not potential_duplicates.empty:

        potential_count = len(
            potential_duplicates
        )

        issues.append(
            {
                "issue": "Potential Duplicates",
                "column": "Multiple Columns",
                "count": potential_count,
                "details": (
                    f"{potential_count} row(s) appear "
                    "to belong to potential duplicate groups."
                ),
            }
        )

    # --------------------------------------------------------
    # INVALID EMAILS
    # --------------------------------------------------------

    invalid_emails = (
        detect_invalid_emails(df)
    )

    if invalid_emails:

        issues.append(
            {
                "issue": "Invalid Email",
                "column": "Email",
                "count": len(
                    invalid_emails
                ),
                "details": (
                    f"{len(invalid_emails)} invalid "
                    "email value(s) found."
                ),
            }
        )

    # --------------------------------------------------------
    # EXTRA WHITESPACE
    # --------------------------------------------------------

    whitespace_issues = (
        detect_extra_whitespace(df)
    )

    if whitespace_issues:

        issues.append(
            {
                "issue": "Extra Whitespace",
                "column": "Text Columns",
                "count": len(
                    whitespace_issues
                ),
                "details": (
                    f"{len(whitespace_issues)} value(s) "
                    "contain leading or trailing whitespace."
                ),
            }
        )

    return issues