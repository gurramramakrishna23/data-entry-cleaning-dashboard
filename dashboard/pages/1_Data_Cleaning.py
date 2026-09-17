import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# PROJECT SETUP
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# IMPORT PROJECT MODULES
# ============================================================

from src.data_inspector import (
    get_column_profile,
    detect_data_quality_issues,
    detect_duplicate_groups,
)

from src.data_cleaner import (
    clean_dataset,
)

from src.data_quality_report import (
    calculate_quality_score,
    get_quality_label,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Data Cleaning",
    page_icon="🧹",
    layout="wide",
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def make_display_safe(df):
    """
    Convert mixed Python object columns into values that
    Streamlit can display safely.
    """

    if df is None:
        return df

    display_df = df.copy()

    for column in display_df.columns:

        if display_df[column].dtype != "object":
            continue

        non_null = (
            display_df[column]
            .dropna()
        )

        if non_null.empty:
            continue

        python_types = (
            non_null
            .map(type)
            .nunique()
        )

        if python_types <= 1:
            continue

        def convert_value(value):

            if pd.isna(value):
                return value

            if isinstance(
                value,
                pd.Timestamp,
            ):
                return value.isoformat()

            return str(value)

        display_df[column] = (
            display_df[column]
            .map(convert_value)
        )

    return display_df


def build_quality_issue_chart(issues):
    """
    Build a chart showing the number of detected issue types.
    """

    issue_types = [
        "Missing Values",
        "Duplicate Rows",
        "Potential Duplicates",
        "Invalid Email",
        "Extra Whitespace",
    ]

    counts = []

    for issue_type in issue_types:

        count = sum(
            issue["issue"] == issue_type
            for issue in issues
        )

        counts.append(count)

    chart_df = pd.DataFrame(
        {
            "Issue Type": issue_types,
            "Count": counts,
        }
    )

    chart_df = chart_df[
        chart_df["Count"] > 0
    ]

    return chart_df


def build_before_after_dataframe(
    original_df,
    cleaned_df,
):
    """
    Create a before/after quality comparison table.
    """

    rows = [
        {
            "Metric": "Rows",
            "Before": len(original_df),
            "After": len(cleaned_df),
            "Change": (
                len(cleaned_df)
                - len(original_df)
            ),
        },
        {
            "Metric": "Columns",
            "Before": len(original_df.columns),
            "After": len(cleaned_df.columns),
            "Change": (
                len(cleaned_df.columns)
                - len(original_df.columns)
            ),
        },
        {
            "Metric": "Missing Values",
            "Before": int(
                original_df
                .isnull()
                .sum()
                .sum()
            ),
            "After": int(
                cleaned_df
                .isnull()
                .sum()
                .sum()
            ),
            "Change": (
                int(
                    cleaned_df
                    .isnull()
                    .sum()
                    .sum()
                )
                -
                int(
                    original_df
                    .isnull()
                    .sum()
                    .sum()
                )
            ),
        },
        {
            "Metric": "Exact Duplicate Rows",
            "Before": int(
                original_df
                .duplicated()
                .sum()
            ),
            "After": int(
                cleaned_df
                .duplicated()
                .sum()
            ),
            "Change": (
                int(
                    cleaned_df
                    .duplicated()
                    .sum()
                )
                -
                int(
                    original_df
                    .duplicated()
                    .sum()
                )
            ),
        },
    ]

    return pd.DataFrame(rows)


# ============================================================
# HEADER
# ============================================================

st.title(
    "🧹 Data Cleaning Workspace"
)

st.markdown(
    """
    ### Inspect, detect and clean your dataset

    This page uses the project's generic data-cleaning
    pipeline and works with different types of CSV and
    Excel datasets.
    """
)


# ============================================================
# CHECK DATASET
# ============================================================

if "original_df" not in st.session_state:

    st.warning(
        "⚠️ No dataset is currently loaded."
    )

    st.info(
        """
        Go to the **Home page** and select the Demo Employee
        Dataset or upload your own CSV/XLSX file.
        """
    )

    st.stop()


original_df = (
    st.session_state["original_df"]
)

dataset_name = (
    st.session_state.get(
        "dataset_name",
        "Current Dataset",
    )
)


# ============================================================
# DATASET HEADER
# ============================================================

st.success(
    f"📁 Dataset: **{dataset_name}**"
)


# ============================================================
# ORIGINAL DATASET METRICS
# ============================================================

st.markdown("---")

st.subheader(
    "📊 Dataset Overview"
)

original_rows = len(
    original_df
)

original_columns = len(
    original_df.columns
)

original_missing = int(
    original_df
    .isnull()
    .sum()
    .sum()
)

original_duplicates = int(
    original_df
    .duplicated()
    .sum()
)

quality_score = calculate_quality_score(
    original_df
)

quality_label = get_quality_label(
    quality_score
)

col1, col2, col3, col4, col5 = (
    st.columns(5)
)

with col1:

    st.metric(
        "Rows",
        f"{original_rows:,}",
    )

with col2:

    st.metric(
        "Columns",
        f"{original_columns:,}",
    )

with col3:

    st.metric(
        "Missing Values",
        f"{original_missing:,}",
    )

with col4:

    st.metric(
        "Duplicate Rows",
        f"{original_duplicates:,}",
    )

with col5:

    st.metric(
        "Quality Score",
        f"{quality_score}/100",
    )

st.caption(
    f"Current quality status: **{quality_label}**"
)


# ============================================================
# ORIGINAL DATASET
# ============================================================

st.markdown("---")

st.subheader(
    "📄 Original Dataset"
)

safe_original_df = make_display_safe(
    original_df
)

st.dataframe(
    safe_original_df,
    width="stretch",
    hide_index=True,
)


# ============================================================
# DATA PROFILE
# ============================================================

st.markdown("---")

st.subheader(
    "🔍 Automatic Data Profile"
)

st.write(
    """
    The inspector identifies column types, missing values,
    unique values, duplicate values and special columns
    such as IDs, emails, phones and dates.
    """
)

profile_df = get_column_profile(
    original_df
)

safe_profile_df = make_display_safe(
    profile_df
)

st.dataframe(
    safe_profile_df,
    width="stretch",
    hide_index=True,
)


# ============================================================
# QUALITY ISSUES
# ============================================================

st.markdown("---")

st.subheader(
    "⚠️ Data Quality Issues"
)

issues = detect_data_quality_issues(
    original_df
)

if not issues:

    st.success(
        "🎉 No common data-quality issues were detected."
    )

else:

    missing_count = sum(
        issue["issue"]
        == "Missing Values"
        for issue in issues
    )

    duplicate_count = sum(
        issue["issue"]
        == "Duplicate Rows"
        for issue in issues
    )

    potential_duplicate_count = sum(
        issue["issue"]
        == "Potential Duplicates"
        for issue in issues
    )

    invalid_email_count = sum(
        issue["issue"]
        == "Invalid Email"
        for issue in issues
    )

    whitespace_count = sum(
        issue["issue"]
        == "Extra Whitespace"
        for issue in issues
    )

    col1, col2, col3, col4, col5 = (
        st.columns(5)
    )

    with col1:

        st.metric(
            "Missing",
            missing_count,
        )

    with col2:

        st.metric(
            "Duplicates",
            duplicate_count,
        )

    with col3:

        st.metric(
            "Potential Duplicates",
            potential_duplicate_count,
        )

    with col4:

        st.metric(
            "Invalid Emails",
            invalid_email_count,
        )

    with col5:

        st.metric(
            "Whitespace",
            whitespace_count,
        )

    issues_df = pd.DataFrame(
        issues
    )

    st.dataframe(
        issues_df,
        width="stretch",
        hide_index=True,
    )

    issue_chart = build_quality_issue_chart(
        issues
    )

    if not issue_chart.empty:

        fig = px.bar(
            issue_chart,
            x="Issue Type",
            y="Count",
            title="Detected Data Quality Issues",
        )

        st.plotly_chart(
            fig,
            width="stretch",
        )


# ============================================================
# POTENTIAL DUPLICATES
# ============================================================

st.markdown("---")

st.subheader(
    "🔎 Potential Duplicate Records"
)

potential_duplicates = (
    detect_duplicate_groups(
        original_df
    )
)

if potential_duplicates.empty:

    st.success(
        "✅ No potential duplicate records were detected."
    )

else:

    st.warning(
        f"⚠️ {len(potential_duplicates):,} "
        "record(s) may be duplicates."
    )

    st.info(
        """
        Potential duplicates are only flagged for review.
        The system does not automatically delete them.
        """
    )

    safe_potential_duplicates = (
        make_display_safe(
            potential_duplicates
        )
    )

    st.dataframe(
        safe_potential_duplicates,
        width="stretch",
        hide_index=True,
    )


# ============================================================
# CLEAN DATASET
# ============================================================

st.markdown("---")

st.subheader(
    "🧹 Automatic Cleaning"
)

st.markdown(
    """
    The generic cleaning engine can perform:

    - Column-name standardization
    - Exact duplicate removal
    - Whitespace cleanup
    - Numeric type conversion
    - Date conversion
    - Boolean normalization
    - Categorical normalization
    - Email normalization
    - Missing-value handling
    """
)

clean_button = st.button(
    "🚀 Clean Dataset",
    type="primary",
    width="stretch",
)


if clean_button:

    with st.spinner(
        "Cleaning dataset..."
    ):

        cleaned_df, cleaning_log = (
            clean_dataset(
                original_df
            )
        )

    st.session_state[
        "cleaned_df"
    ] = cleaned_df

    st.session_state[
        "cleaning_log"
    ] = cleaning_log

    st.success(
        "✅ Dataset cleaning completed successfully!"
    )


# ============================================================
# CLEANING RESULTS
# ============================================================

if "cleaned_df" not in st.session_state:

    st.info(
        "Click **Clean Dataset** to generate the cleaned dataset."
    )

    st.stop()


cleaned_df = (
    st.session_state[
        "cleaned_df"
    ]
)

cleaning_log = (
    st.session_state.get(
        "cleaning_log",
        [],
    )
)


# ============================================================
# CLEANED QUALITY SCORE
# ============================================================

cleaned_quality_score = (
    calculate_quality_score(
        cleaned_df
    )
)

cleaned_quality_label = (
    get_quality_label(
        cleaned_quality_score
    )
)


# ============================================================
# CLEANING SUMMARY
# ============================================================

st.markdown("---")

st.subheader(
    "✨ Cleaning Results"
)

score_col1, score_col2 = (
    st.columns(2)
)

with score_col1:

    st.metric(
        "Before Cleaning",
        f"{quality_score}/100",
    )

    st.caption(
        quality_label
    )

with score_col2:

    score_difference = (
        cleaned_quality_score
        - quality_score
    )

    st.metric(
        "After Cleaning",
        f"{cleaned_quality_score}/100",
        delta=score_difference,
    )

    st.caption(
        cleaned_quality_label
    )


# ============================================================
# BEFORE / AFTER
# ============================================================

st.markdown("---")

st.subheader(
    "📈 Before vs After"
)

comparison_df = (
    build_before_after_dataframe(
        original_df,
        cleaned_df,
    )
)

st.dataframe(
    comparison_df,
    width="stretch",
    hide_index=True,
)


# ============================================================
# CLEANING METRICS
# ============================================================

before_rows = len(
    original_df
)

after_rows = len(
    cleaned_df
)

before_missing = int(
    original_df
    .isnull()
    .sum()
    .sum()
)

after_missing = int(
    cleaned_df
    .isnull()
    .sum()
    .sum()
)

before_duplicates = int(
    original_df
    .duplicated()
    .sum()
)

after_duplicates = int(
    cleaned_df
    .duplicated()
    .sum()
)

col1, col2, col3, col4 = (
    st.columns(4)
)

with col1:

    st.metric(
        "Rows After",
        f"{after_rows:,}",
        delta=(
            after_rows
            - before_rows
        ),
    )

with col2:

    st.metric(
        "Missing After",
        f"{after_missing:,}",
        delta=(
            after_missing
            - before_missing
        ),
    )

with col3:

    st.metric(
        "Duplicates After",
        f"{after_duplicates:,}",
        delta=(
            after_duplicates
            - before_duplicates
        ),
    )

with col4:

    st.metric(
        "Columns After",
        f"{len(cleaned_df.columns):,}",
        delta=(
            len(cleaned_df.columns)
            - len(original_df.columns)
        ),
    )


# ============================================================
# CLEANING LOG
# ============================================================

st.markdown("---")

st.subheader(
    "📋 Cleaning Operations"
)

if cleaning_log:

    cleaning_log_df = pd.DataFrame(
        cleaning_log
    )

    st.dataframe(
        cleaning_log_df,
        width="stretch",
        hide_index=True,
    )

else:

    st.success(
        "✅ No cleaning operations were required."
    )


# ============================================================
# CLEANED DATASET
# ============================================================

st.markdown("---")

st.subheader(
    "✨ Cleaned Dataset"
)

safe_cleaned_df = make_display_safe(
    cleaned_df
)

st.dataframe(
    safe_cleaned_df,
    width="stretch",
    hide_index=True,
)


# ============================================================
# CLEANED DATA PROFILE
# ============================================================

st.markdown("---")

st.subheader(
    "🔍 Cleaned Data Profile"
)

cleaned_profile = get_column_profile(
    cleaned_df
)

safe_cleaned_profile = (
    make_display_safe(
        cleaned_profile
    )
)

st.dataframe(
    safe_cleaned_profile,
    width="stretch",
    hide_index=True,
)


# ============================================================
# NUMERIC ANALYSIS
# ============================================================

numeric_columns = (
    cleaned_df
    .select_dtypes(
        include="number"
    )
    .columns
    .tolist()
)

if numeric_columns:

    st.markdown("---")

    st.subheader(
        "📊 Numeric Data Analysis"
    )

    selected_numeric = st.selectbox(
        "Select a numeric column",
        numeric_columns,
    )

    numeric_data = (
        cleaned_df[
            [selected_numeric]
        ]
        .dropna()
    )

    if not numeric_data.empty:

        fig = px.histogram(
            numeric_data,
            x=selected_numeric,
            title=(
                f"Distribution of "
                f"{selected_numeric}"
            ),
        )

        st.plotly_chart(
            fig,
            width="stretch",
        )


# ============================================================
# CATEGORICAL ANALYSIS
# ============================================================

categorical_columns = (
    cleaned_df
    .select_dtypes(
        include=[
            "object",
            "string",
            "category",
        ]
    )
    .columns
    .tolist()
)

if categorical_columns:

    st.markdown("---")

    st.subheader(
        "📊 Categorical Data Analysis"
    )

    selected_category = (
        st.selectbox(
            "Select a categorical column",
            categorical_columns,
        )
    )

    category_counts = (
        cleaned_df[
            selected_category
        ]
        .astype(str)
        .value_counts()
        .head(20)
        .reset_index()
    )

    category_counts.columns = [
        selected_category,
        "Count",
    ]

    if not category_counts.empty:

        fig = px.bar(
            category_counts,
            x=selected_category,
            y="Count",
            title=(
                f"Distribution of "
                f"{selected_category}"
            ),
        )

        st.plotly_chart(
            fig,
            width="stretch",
        )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "Data Cleaning Workspace | "
    "Python • Pandas • Streamlit • Plotly"
)