import re

import numpy as np
import pandas as pd


# ============================================================
# COLUMN NAME CLEANING
# ============================================================

def clean_column_names(df):
    """
    Standardize column names.
    """

    cleaned = df.copy()

    new_columns = []

    for column in cleaned.columns:

        name = str(column).strip()

        name = re.sub(
            r"[^A-Za-z0-9]+",
            "_",
            name,
        )

        name = name.strip("_")

        if not name:
            name = "Column"

        new_columns.append(
            name
        )

    seen = {}
    unique_columns = []

    for name in new_columns:

        if name not in seen:

            seen[name] = 0

            unique_columns.append(
                name
            )

        else:

            seen[name] += 1

            unique_columns.append(
                f"{name}_{seen[name]}"
            )

    cleaned.columns = (
        unique_columns
    )

    return cleaned


# ============================================================
# DUPLICATE REMOVAL
# ============================================================

def remove_duplicate_rows(df):
    """
    Remove completely identical rows.
    """

    cleaned = df.copy()

    before = len(cleaned)

    cleaned = (
        cleaned.drop_duplicates()
    )

    removed = (
        before
        - len(cleaned)
    )

    return cleaned, removed


# ============================================================
# TEXT CLEANING
# ============================================================

def clean_text_columns(df):
    """
    Remove leading and trailing whitespace from text values.
    """

    cleaned = df.copy()

    changes = 0

    for column in cleaned.columns:

        if not (
            pd.api.types.is_object_dtype(
                cleaned[column]
            )
            or pd.api.types.is_string_dtype(
                cleaned[column]
            )
        ):

            continue

        before_values = (
            cleaned[column].copy()
        )

        cleaned[column] = (
            cleaned[column].apply(
                lambda value:
                value.strip()
                if isinstance(
                    value,
                    str,
                )
                else value
            )
        )

        changes += int(
            (
                before_values.astype(str)
                != cleaned[column].astype(str)
            ).sum()
        )

    return cleaned, changes


# ============================================================
# NUMERIC CONVERSION
# ============================================================

def convert_numeric_columns(df):
    """
    Convert text columns to numeric when at least 80% of
    non-null values can be converted.
    """

    cleaned = df.copy()

    converted_columns = []

    for column in cleaned.columns:

        if not (
            pd.api.types.is_object_dtype(
                cleaned[column]
            )
            or pd.api.types.is_string_dtype(
                cleaned[column]
            )
        ):

            continue

        series = cleaned[column]

        non_null = (
            series.dropna()
        )

        if non_null.empty:
            continue

        converted = pd.to_numeric(
            series,
            errors="coerce",
        )

        original_non_null_count = (
            series.notna().sum()
        )

        converted_non_null_count = (
            converted.notna().sum()
        )

        if original_non_null_count == 0:
            continue

        conversion_rate = (
            converted_non_null_count
            / original_non_null_count
        )

        if conversion_rate >= 0.80:

            cleaned[column] = (
                converted
            )

            converted_columns.append(
                column
            )

    return (
        cleaned,
        converted_columns,
    )


# ============================================================
# DATE CONVERSION
# ============================================================

def convert_date_columns(df):
    """
    Convert text columns to dates when at least 80% of
    non-null values can be interpreted as dates.
    """

    cleaned = df.copy()

    converted_columns = []

    for column in cleaned.columns:

        series = cleaned[column]

        if pd.api.types.is_datetime64_any_dtype(
            series
        ):

            continue

        if not (
            pd.api.types.is_object_dtype(
                series
            )
            or pd.api.types.is_string_dtype(
                series
            )
        ):

            continue

        non_null = (
            series.dropna()
        )

        if non_null.empty:
            continue

        if pd.api.types.is_numeric_dtype(
            series
        ):

            continue

        # Avoid converting obvious text fields.
        column_name = (
            str(column).lower()
        )

        date_name_hint = (
            "date" in column_name
            or "time" in column_name
            or "dob" in column_name
            or "year" in column_name
        )

        if not date_name_hint:
            continue

        try:

            converted = pd.to_datetime(
                series,
                errors="coerce",
                dayfirst=True,
                format="mixed",
            )

        except TypeError:

            # Compatibility fallback for older
            # pandas versions.
            converted = pd.to_datetime(
                series,
                errors="coerce",
                dayfirst=True,
            )

        original_non_null_count = (
            series.notna().sum()
        )

        converted_non_null_count = (
            converted.notna().sum()
        )

        if original_non_null_count == 0:
            continue

        conversion_rate = (
            converted_non_null_count
            / original_non_null_count
        )

        if conversion_rate >= 0.80:

            cleaned[column] = (
                converted
            )

            converted_columns.append(
                column
            )

    return (
        cleaned,
        converted_columns,
    )


# ============================================================
# EMAIL NORMALIZATION
# ============================================================

def normalize_email_columns(df):
    """
    Normalize email columns and detect invalid email values.
    """

    cleaned = df.copy()

    email_columns = []

    invalid_counts = {}

    email_pattern = (
        r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    )

    for column in cleaned.columns:

        if "email" not in str(
            column
        ).lower():

            continue

        email_columns.append(
            column
        )

        cleaned[column] = (
            cleaned[column]
            .astype("string")
            .str.strip()
            .str.lower()
        )

        non_null = (
            cleaned[column]
            .dropna()
        )

        if non_null.empty:

            invalid_counts[column] = 0

            continue

        valid = (
            non_null
            .str.match(
                email_pattern,
                na=False,
            )
        )

        invalid_counts[column] = int(
            (~valid).sum()
        )

    return (
        cleaned,
        email_columns,
        invalid_counts,
    )


# ============================================================
# BOOLEAN NORMALIZATION
# ============================================================

def normalize_boolean_columns(df):
    """
    Normalize genuine Boolean columns.

    Important:
    'active' and 'inactive' are NOT treated as Boolean values
    because they are commonly used as categorical status
    values.
    """

    cleaned = df.copy()

    converted_columns = []

    true_values = {
        "true",
        "yes",
        "y",
        "1",
    }

    false_values = {
        "false",
        "no",
        "n",
        "0",
    }

    for column in cleaned.columns:

        series = cleaned[column]

        if not (
            pd.api.types.is_object_dtype(
                series
            )
            or pd.api.types.is_string_dtype(
                series
            )
        ):

            continue

        # Do not convert obvious status columns.
        column_name = (
            str(column).lower()
        )

        if (
            "status" in column_name
            or "state" in column_name
        ):

            continue

        non_null = (
            series.dropna()
        )

        if non_null.empty:
            continue

        normalized = (
            non_null
            .astype(str)
            .str.strip()
            .str.lower()
        )

        unique_values = set(
            normalized.unique()
        )

        allowed_values = (
            true_values
            | false_values
        )

        if (
            unique_values
            and unique_values.issubset(
                allowed_values
            )
        ):

            normalized_full = (
                cleaned[column]
                .astype("string")
                .str.strip()
                .str.lower()
            )

            cleaned[column] = (
                normalized_full.map(
                    lambda value:
                    True
                    if value in true_values
                    else (
                        False
                        if value in false_values
                        else pd.NA
                    )
                )
            )

            converted_columns.append(
                column
            )

    return (
        cleaned,
        converted_columns,
    )


# ============================================================
# CATEGORICAL NORMALIZATION
# ============================================================

def normalize_categorical_columns(df):
    """
    Normalize low-cardinality text columns.
    """

    cleaned = df.copy()

    normalized_columns = []

    for column in cleaned.columns:

        series = cleaned[column]

        if not (
            pd.api.types.is_object_dtype(
                series
            )
            or pd.api.types.is_string_dtype(
                series
            )
        ):

            continue

        non_null = (
            series.dropna()
        )

        if non_null.empty:
            continue

        unique_count = (
            non_null.nunique()
        )

        if unique_count <= max(
            20,
            int(
                len(non_null)
                * 0.5
            ),
        ):

            cleaned[column] = (
                cleaned[column]
                .astype("string")
                .str.strip()
            )

            normalized_columns.append(
                column
            )

    return (
        cleaned,
        normalized_columns,
    )


# ============================================================
# MISSING VALUE HANDLING
# ============================================================

def fill_missing_values(df):
    """
    Fill missing numeric values using median and text
    values using mode.
    """

    cleaned = df.copy()

    missing_log = []

    for column in cleaned.columns:

        missing_before = int(
            cleaned[column]
            .isnull()
            .sum()
        )

        if missing_before == 0:
            continue

        series = cleaned[column]

        # ----------------------------------------------------
        # NUMERIC
        # ----------------------------------------------------

        if pd.api.types.is_numeric_dtype(
            series
        ):

            median_value = (
                series.median()
            )

            if pd.notna(
                median_value
            ):

                cleaned[column] = (
                    series.fillna(
                        median_value
                    )
                )

                missing_after = int(
                    cleaned[column]
                    .isnull()
                    .sum()
                )

                missing_log.append(
                    {
                        "Column": column,
                        "Strategy": "Median",
                        "Values Filled": (
                            missing_before
                            - missing_after
                        ),
                    }
                )

        # ----------------------------------------------------
        # TEXT / CATEGORICAL
        # ----------------------------------------------------

        elif (
            pd.api.types.is_object_dtype(
                series
            )
            or pd.api.types.is_string_dtype(
                series
            )
            or pd.api.types.is_categorical_dtype(
                series
            )
        ):

            mode_values = (
                series.mode(
                    dropna=True
                )
            )

            if not mode_values.empty:

                mode_value = (
                    mode_values.iloc[0]
                )

                cleaned[column] = (
                    series.fillna(
                        mode_value
                    )
                )

                missing_after = int(
                    cleaned[column]
                    .isnull()
                    .sum()
                )

                missing_log.append(
                    {
                        "Column": column,
                        "Strategy": "Mode",
                        "Values Filled": (
                            missing_before
                            - missing_after
                        ),
                    }
                )

    return (
        cleaned,
        missing_log,
    )


# ============================================================
# COMPLETE CLEANING PIPELINE
# ============================================================

def clean_dataset(df):
    """
    Run the complete generic data-cleaning pipeline.
    """

    cleaned = df.copy()

    cleaning_log = []

    # --------------------------------------------------------
    # 1. COLUMN NAMES
    # --------------------------------------------------------

    old_columns = list(
        cleaned.columns
    )

    cleaned = clean_column_names(
        cleaned
    )

    if old_columns != list(
        cleaned.columns
    ):

        cleaning_log.append(
            {
                "Operation":
                    "Column Name Standardization",
                "Details":
                    (
                        "Standardized column names "
                        "using letters, numbers and underscores."
                    ),
            }
        )

    # --------------------------------------------------------
    # 2. EXACT DUPLICATES
    # --------------------------------------------------------

    (
        cleaned,
        duplicates_removed,
    ) = remove_duplicate_rows(
        cleaned
    )

    if duplicates_removed > 0:

        cleaning_log.append(
            {
                "Operation":
                    "Duplicate Removal",
                "Details":
                    (
                        f"Removed {duplicates_removed} "
                        "completely duplicate row(s)."
                    ),
            }
        )

    # --------------------------------------------------------
    # 3. WHITESPACE
    # --------------------------------------------------------

    (
        cleaned,
        whitespace_changes,
    ) = clean_text_columns(
        cleaned
    )

    if whitespace_changes > 0:

        cleaning_log.append(
            {
                "Operation":
                    "Whitespace Cleanup",
                "Details":
                    (
                        f"Cleaned {whitespace_changes} "
                        "text value(s)."
                    ),
            }
        )

    # --------------------------------------------------------
    # 4. NUMERIC CONVERSION
    # --------------------------------------------------------

    (
        cleaned,
        numeric_columns,
    ) = convert_numeric_columns(
        cleaned
    )

    if numeric_columns:

        cleaning_log.append(
            {
                "Operation":
                    "Numeric Conversion",
                "Details":
                    (
                        "Converted columns: "
                        + ", ".join(
                            map(
                                str,
                                numeric_columns,
                            )
                        )
                    ),
            }
        )

    # --------------------------------------------------------
    # 5. DATE CONVERSION
    # --------------------------------------------------------

    (
        cleaned,
        date_columns,
    ) = convert_date_columns(
        cleaned
    )

    if date_columns:

        cleaning_log.append(
            {
                "Operation":
                    "Date Conversion",
                "Details":
                    (
                        "Converted columns: "
                        + ", ".join(
                            map(
                                str,
                                date_columns,
                            )
                        )
                    ),
            }
        )

    # --------------------------------------------------------
    # 6. BOOLEAN CONVERSION
    # --------------------------------------------------------

    (
        cleaned,
        boolean_columns,
    ) = normalize_boolean_columns(
        cleaned
    )

    if boolean_columns:

        cleaning_log.append(
            {
                "Operation":
                    "Boolean Normalization",
                "Details":
                    (
                        "Converted columns: "
                        + ", ".join(
                            map(
                                str,
                                boolean_columns,
                            )
                        )
                    ),
            }
        )

    # --------------------------------------------------------
    # 7. CATEGORICAL NORMALIZATION
    # --------------------------------------------------------

    (
        cleaned,
        categorical_columns,
    ) = normalize_categorical_columns(
        cleaned
    )

    if categorical_columns:

        cleaning_log.append(
            {
                "Operation":
                    "Categorical Normalization",
                "Details":
                    (
                        "Normalized columns: "
                        + ", ".join(
                            map(
                                str,
                                categorical_columns,
                            )
                        )
                    ),
            }
        )

    # --------------------------------------------------------
    # 8. EMAIL NORMALIZATION
    # --------------------------------------------------------

    (
        cleaned,
        email_columns,
        invalid_email_counts,
    ) = normalize_email_columns(
        cleaned
    )

    if email_columns:

        invalid_total = sum(
            invalid_email_counts.values()
        )

        cleaning_log.append(
            {
                "Operation":
                    "Email Normalization",
                "Details":
                    (
                        f"Processed {len(email_columns)} "
                        "email column(s). "
                        f"Invalid emails detected: "
                        f"{invalid_total}."
                    ),
            }
        )

    # --------------------------------------------------------
    # 9. MISSING VALUES
    # --------------------------------------------------------

    (
        cleaned,
        missing_log,
    ) = fill_missing_values(
        cleaned
    )

    for item in missing_log:

        cleaning_log.append(
            {
                "Operation":
                    "Missing Value Handling",
                "Details":
                    (
                        f"{item['Column']}: "
                        f"{item['Strategy']} strategy, "
                        f"{item['Values Filled']} "
                        "value(s) filled."
                    ),
            }
        )

    # --------------------------------------------------------
    # 10. FINAL CLEANUP
    # --------------------------------------------------------

    cleaned = (
        cleaned.reset_index(
            drop=True
        )
    )

    cleaned = cleaned.replace(
        [np.inf, -np.inf],
        np.nan,
    )

    return (
        cleaned,
        cleaning_log,
    )