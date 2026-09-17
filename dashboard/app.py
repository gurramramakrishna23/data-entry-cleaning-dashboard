import io
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.file_loader import (
    load_dataset,
    validate_dataset,
    get_dataset_summary,
)

from src.data_inspector import (
    get_column_profile,
    detect_data_quality_issues,
    detect_duplicate_groups,
)

from src.data_cleaner import clean_dataset

from src.data_quality_report import (
    generate_report,
    calculate_quality_score,
    get_quality_label,
)


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Data Cleaning & Quality Platform",
    page_icon="🧹",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def make_display_safe(df):
    """
    Prepare a DataFrame for safe Streamlit display.

    Mixed Python types inside object columns can cause
    PyArrow serialization problems.

    This function only changes the display copy.
    The original DataFrame remains unchanged.
    """

    if df is None:
        return df

    display_df = df.copy()

    for column in display_df.columns:

        if display_df[column].dtype != "object":
            continue

        non_null = display_df[column].dropna()

        if non_null.empty:
            continue

        python_types = (
            non_null.map(type).nunique()
        )

        if python_types > 1:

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


def clear_cleaning_state():

    keys_to_remove = [
        "cleaned_df",
        "cleaning_log",
        "original_df",
        "dataset_name",
        "dataset_key",
        "quality_report",
    ]

    for key in keys_to_remove:

        if key in st.session_state:
            del st.session_state[key]


def build_issue_chart(issues):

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


# ============================================================
# HEADER
# ============================================================

st.title(
    "🧹 Data Cleaning & Quality Platform"
)

st.markdown(
    """
    ### Turn raw data into analysis-ready data

    Upload a CSV or Excel dataset and automatically:

    **Upload → Inspect → Detect → Clean → Analyze → Report → Export**
    """
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.header("📁 Choose Dataset")

    dataset_mode = st.radio(
        "Dataset source",
        [
            "🎯 Demo Employee Dataset",
            "📤 Upload Your Own Dataset",
        ],
    )

    st.markdown("---")

    st.caption("Supported formats")

    st.write("• CSV")
    st.write("• Excel (.xlsx)")

    st.markdown("---")

    st.caption(
        "💡 Use the demo dataset first to explore "
        "the complete workflow."
    )


# ============================================================
# DATASET LOADING
# ============================================================

if dataset_mode == "🎯 Demo Employee Dataset":

    demo_file = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / "employee_data.xlsx"
    )

    if not demo_file.exists():

        st.error(
            "Demo dataset not found."
        )

        st.code(
            str(demo_file)
        )

        st.stop()

    try:

        df = pd.read_excel(
            demo_file
        )

        dataset_name = (
            "Demo Employee Dataset"
        )

        source_filename = (
            demo_file.name
        )

    except Exception as error:

        st.error(
            f"Unable to load demo dataset: {error}"
        )

        st.stop()

    st.sidebar.success(
        "Demo dataset loaded"
    )

    st.sidebar.info(
        "This dataset contains intentional "
        "data-quality problems."
    )

else:

    uploaded_file = st.sidebar.file_uploader(
        "Upload your raw dataset",
        type=[
            "csv",
            "xlsx",
        ],
        help=(
            "Upload a CSV or Excel file "
            "for automatic inspection and cleaning."
        ),
    )

    if uploaded_file is None:

        st.info(
            "👆 Upload a CSV or Excel file "
            "from the sidebar to begin."
        )

        st.markdown("---")

        st.subheader(
            "🚀 How the platform works"
        )

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.markdown(
                "### 1️⃣ Upload"
            )

            st.write(
                "Upload your raw CSV or Excel dataset."
            )

        with col2:

            st.markdown(
                "### 2️⃣ Inspect"
            )

            st.write(
                "Automatically profile your dataset."
            )

        with col3:

            st.markdown(
                "### 3️⃣ Clean"
            )

            st.write(
                "Automatically handle common data issues."
            )

        with col4:

            st.markdown(
                "### 4️⃣ Analyze"
            )

            st.write(
                "Explore data and run SQL analysis."
            )

        st.markdown("---")

        st.subheader(
            "✨ Automatic Detection"
        )

        col1, col2 = st.columns(2)

        with col1:

            st.markdown(
                """
                **Data Structure**

                - Numeric columns
                - Text columns
                - Date columns
                - Email columns
                - Boolean columns
                - ID columns
                """
            )

        with col2:

            st.markdown(
                """
                **Data Quality**

                - Missing values
                - Duplicate rows
                - Potential duplicates
                - Invalid emails
                - Extra whitespace
                - Type inconsistencies
                """
            )

        st.markdown("---")

        st.info(
            "💡 Try the **Demo Employee Dataset** "
            "to see the complete workflow."
        )

        st.stop()

    try:

        df = load_dataset(
            uploaded_file
        )

        dataset_name = (
            uploaded_file.name
        )

        source_filename = (
            uploaded_file.name
        )

    except ValueError as error:

        st.error(
            str(error)
        )

        st.stop()

    st.sidebar.success(
        f"Loaded: {uploaded_file.name}"
    )


# ============================================================
# VALIDATE DATASET
# ============================================================

is_valid, validation_message = (
    validate_dataset(df)
)

if not is_valid:

    st.error(
        validation_message
    )

    st.stop()


# ============================================================
# SESSION STATE
# ============================================================

current_dataset_key = (
    f"{dataset_mode}|"
    f"{source_filename}|"
    f"{len(df)}|"
    f"{len(df.columns)}"
)

previous_dataset_key = (
    st.session_state.get(
        "dataset_key"
    )
)

if (
    previous_dataset_key is not None
    and previous_dataset_key
    != current_dataset_key
):

    clear_cleaning_state()

st.session_state[
    "dataset_key"
] = current_dataset_key

st.session_state[
    "original_df"
] = df

st.session_state[
    "dataset_name"
] = dataset_name


# ============================================================
# DATASET MODE MESSAGE
# ============================================================

if dataset_mode == "🎯 Demo Employee Dataset":

    st.info(
        """
        🎯 **Demo Mode**

        This built-in employee dataset intentionally contains
        data-quality issues such as missing values, inconsistent
        values, duplicate records, and an invalid email.
        """
    )

else:

    st.success(
        f"📤 **Uploaded:** {source_filename}"
    )


# ============================================================
# DATASET OVERVIEW
# ============================================================

summary = get_dataset_summary(
    df
)

quality_score = calculate_quality_score(
    df
)

quality_label = get_quality_label(
    quality_score
)

st.markdown("---")

st.subheader(
    "📊 Dataset Overview"
)

col1, col2, col3, col4, col5, col6 = (
    st.columns(6)
)

with col1:

    st.metric(
        "Rows",
        f"{summary['rows']:,}",
    )

with col2:

    st.metric(
        "Columns",
        f"{summary['columns']:,}",
    )

with col3:

    st.metric(
        "Missing Values",
        f"{summary['missing_values']:,}",
    )

with col4:

    st.metric(
        "Duplicate Rows",
        f"{summary['duplicate_rows']:,}",
    )

with col5:

    st.metric(
        "Numeric Columns",
        f"{summary['numeric_columns']:,}",
    )

with col6:

    st.metric(
        "Text Columns",
        f"{summary['text_columns']:,}",
    )


# ============================================================
# QUALITY SCORE
# ============================================================

st.markdown("---")

st.subheader(
    "🎯 Data Quality Score"
)

score_col1, score_col2 = (
    st.columns([1, 2])
)

with score_col1:

    st.metric(
        "Quality Score",
        f"{quality_score}/100",
    )

    st.caption(
        quality_label
    )

with score_col2:

    st.progress(
        quality_score / 100
    )

    if quality_score >= 90:

        st.success(
            "Your dataset is in excellent condition."
        )

    elif quality_score >= 75:

        st.info(
            "Your dataset is generally good, "
            "but some improvements may be useful."
        )

    elif quality_score >= 50:

        st.warning(
            "Your dataset needs cleaning "
            "before analysis."
        )

    else:

        st.error(
            "Your dataset contains significant "
            "quality problems."
        )


# ============================================================
# ORIGINAL DATASET
# ============================================================

st.markdown("---")

st.subheader(
    "📄 Original Dataset"
)

safe_original_df = make_display_safe(
    df
)

st.dataframe(
    safe_original_df,
    width="stretch",
    hide_index=True,
)


# ============================================================
# AUTOMATIC DATA PROFILE
# ============================================================

st.markdown("---")

st.subheader(
    "🔍 Automatic Data Profile"
)

profile = get_column_profile(
    df
)

safe_profile = make_display_safe(
    profile
)

st.dataframe(
    safe_profile,
    width="stretch",
    hide_index=True,
)


# ============================================================
# DATA QUALITY ISSUES
# ============================================================

st.markdown("---")

st.subheader(
    "⚠️ Detected Data Quality Issues"
)

issues = detect_data_quality_issues(
    df
)

if issues:

    missing_issues = sum(
        issue["issue"]
        == "Missing Values"
        for issue in issues
    )

    duplicate_issues = sum(
        issue["issue"]
        == "Duplicate Rows"
        for issue in issues
    )

    potential_duplicate_issues = sum(
        issue["issue"]
        == "Potential Duplicates"
        for issue in issues
    )

    email_issues = sum(
        issue["issue"]
        == "Invalid Email"
        for issue in issues
    )

    whitespace_issues = sum(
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
            missing_issues,
        )

    with col2:

        st.metric(
            "Duplicates",
            duplicate_issues,
        )

    with col3:

        st.metric(
            "Potential Duplicates",
            potential_duplicate_issues,
        )

    with col4:

        st.metric(
            "Invalid Emails",
            email_issues,
        )

    with col5:

        st.metric(
            "Whitespace",
            whitespace_issues,
        )

    issues_df = pd.DataFrame(
        issues
    )

    st.dataframe(
        issues_df,
        width="stretch",
        hide_index=True,
    )

    issue_chart = build_issue_chart(
        issues
    )

    if not issue_chart.empty:

        fig = px.bar(
            issue_chart,
            x="Issue Type",
            y="Count",
            title="Detected Quality Issues",
        )

        st.plotly_chart(
            fig,
            width="stretch",
        )

else:

    st.success(
        "🎉 No common data-quality issues were detected."
    )


# ============================================================
# POTENTIAL DUPLICATES
# ============================================================

st.markdown("---")

st.subheader(
    "🔎 Potential Duplicate Records"
)

potential_duplicates = (
    detect_duplicate_groups(df)
)

if potential_duplicates.empty:

    st.success(
        "✅ No potential duplicate records were detected."
    )

else:

    st.warning(
        f"⚠️ {len(potential_duplicates)} record(s) "
        "may be duplicates and should be reviewed."
    )

    st.info(
        """
        Potential duplicates are flagged for human review.
        They are **NOT automatically deleted**.
        """
    )

    safe_duplicates = (
        make_display_safe(
            potential_duplicates
        )
    )

    st.dataframe(
        safe_duplicates,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Identifier columns such as ID or Employee_ID "
        "are ignored when looking for potential duplicates."
    )


# ============================================================
# AUTOMATIC CLEANING
# ============================================================

st.markdown("---")

st.subheader(
    "🧹 Automatic Cleaning"
)

st.write(
    """
    The cleaning engine performs generic transformations:

    **Column names → duplicates → whitespace → numeric types
    → dates → booleans → categories → emails → missing values**
    """
)

if st.button(
    "🚀 Clean Dataset",
    type="primary",
    width="stretch",
):

    with st.spinner(
        "Inspecting and cleaning your dataset..."
    ):

        cleaned_df, cleaning_log = (
            clean_dataset(df)
        )

    st.session_state[
        "cleaned_df"
    ] = cleaned_df

    st.session_state[
        "cleaning_log"
    ] = cleaning_log

    st.session_state[
        "original_df"
    ] = df

    st.session_state[
        "dataset_name"
    ] = dataset_name

    st.success(
        "✅ Dataset cleaning completed successfully!"
    )


# ============================================================
# CLEANING RESULTS
# ============================================================

if "cleaned_df" in st.session_state:

    cleaned_df = (
        st.session_state[
            "cleaned_df"
        ]
    )

    cleaning_log = (
        st.session_state[
            "cleaning_log"
        ]
    )

    original_df = (
        st.session_state[
            "original_df"
        ]
    )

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

    st.markdown("---")

    st.subheader(
        "✨ Cleaning Results"
    )

    before_score_col, after_score_col = (
        st.columns(2)
    )

    with before_score_col:

        st.metric(
            "Before Cleaning",
            f"{quality_score}/100",
        )

        st.caption(
            quality_label
        )

    with after_score_col:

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

    # --------------------------------------------------------
    # BEFORE / AFTER
    # --------------------------------------------------------

    before_missing = int(
        original_df.isnull()
        .sum()
        .sum()
    )

    after_missing = int(
        cleaned_df.isnull()
        .sum()
        .sum()
    )

    before_duplicates = int(
        original_df.duplicated()
        .sum()
    )

    after_duplicates = int(
        cleaned_df.duplicated()
        .sum()
    )

    before_rows = len(
        original_df
    )

    after_rows = len(
        cleaned_df
    )

    before_columns = len(
        original_df.columns
    )

    after_columns = len(
        cleaned_df.columns
    )

    st.markdown("---")

    st.subheader(
        "📈 Before vs After"
    )

    col1, col2, col3, col4 = (
        st.columns(4)
    )

    with col1:

        st.metric(
            "Rows",
            after_rows,
            delta=(
                after_rows
                - before_rows
            ),
        )

    with col2:

        st.metric(
            "Missing Values",
            after_missing,
            delta=(
                after_missing
                - before_missing
            ),
        )

    with col3:

        st.metric(
            "Duplicate Rows",
            after_duplicates,
            delta=(
                after_duplicates
                - before_duplicates
            ),
        )

    with col4:

        st.metric(
            "Columns",
            after_columns,
            delta=(
                after_columns
                - before_columns
            ),
        )

    # --------------------------------------------------------
    # CLEANING LOG
    # --------------------------------------------------------

    st.markdown("---")

    st.subheader(
        "📋 Cleaning Operations"
    )

    if cleaning_log:

        cleaning_log_df = (
            pd.DataFrame(
                cleaning_log
            )
        )

        st.dataframe(
            cleaning_log_df,
            width="stretch",
            hide_index=True,
        )

    else:

        st.info(
            "No cleaning operations were required."
        )

    # --------------------------------------------------------
    # CLEANED DATA
    # --------------------------------------------------------

    st.markdown("---")

    st.subheader(
        "✨ Cleaned Dataset"
    )

    safe_cleaned_df = (
        make_display_safe(
            cleaned_df
        )
    )

    st.dataframe(
        safe_cleaned_df,
        width="stretch",
        hide_index=True,
    )

    # --------------------------------------------------------
    # NUMERIC ANALYSIS
    # --------------------------------------------------------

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

        selected_numeric = (
            st.selectbox(
                "Select a numeric column",
                numeric_columns,
            )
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

    # --------------------------------------------------------
    # CATEGORICAL ANALYSIS
    # --------------------------------------------------------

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
# DATA QUALITY REPORT
# ============================================================

st.markdown("---")

st.subheader(
    "📄 Data Quality Report"
)

st.write(
    """
    Generate a professional text report containing:

    - Dataset summary
    - Column profile
    - Missing-value analysis
    - Duplicate analysis
    - Potential duplicate analysis
    - Data-quality issues
    - Numeric statistics
    - Categorical statistics
    - Cleaning results
    - Recommendations
    """
)

if st.button(
    "📄 Generate Quality Report",
    width="stretch",
):

    current_cleaned_df = (
        st.session_state.get(
            "cleaned_df"
        )
    )

    current_cleaning_log = (
        st.session_state.get(
            "cleaning_log"
        )
    )

    with st.spinner(
        "Generating data-quality report..."
    ):

        report = generate_report(
            df=df,
            dataset_name=dataset_name,
            cleaning_log=current_cleaning_log,
            cleaned_df=current_cleaned_df,
        )

    st.session_state[
        "quality_report"
    ] = report

    st.success(
        "✅ Quality report generated successfully!"
    )


# ============================================================
# REPORT PREVIEW + DOWNLOAD
# ============================================================

if "quality_report" in st.session_state:

    report = (
        st.session_state[
            "quality_report"
        ]
    )

    st.markdown("---")

    st.subheader(
        "👀 Report Preview"
    )

    with st.expander(
        "📄 Open Full Report",
        expanded=True,
    ):

        st.code(
            report,
            language="text",
        )

    report_filename = (
        f"{Path(source_filename).stem}"
        "_data_quality_report.txt"
    )

    st.download_button(
        label="⬇️ Download Quality Report",
        data=report.encode(
            "utf-8"
        ),
        file_name=report_filename,
        mime="text/plain",
        width="stretch",
    )


# ============================================================
# DOWNLOAD CLEANED DATASET
# ============================================================

if "cleaned_df" in st.session_state:

    cleaned_df = (
        st.session_state[
            "cleaned_df"
        ]
    )

    st.markdown("---")

    st.subheader(
        "📥 Download Cleaned Dataset"
    )

    original_name = (
        Path(
            source_filename
        ).stem
    )

    # --------------------------------------------------------
    # CSV
    # --------------------------------------------------------

    csv_data = (
        cleaned_df
        .to_csv(
            index=False
        )
        .encode(
            "utf-8"
        )
    )

    st.download_button(
        label="⬇️ Download CSV",
        data=csv_data,
        file_name=(
            f"{original_name}"
            "_cleaned.csv"
        ),
        mime="text/csv",
        width="stretch",
    )

    # --------------------------------------------------------
    # Excel
    # --------------------------------------------------------

    excel_buffer = (
        io.BytesIO()
    )

    with pd.ExcelWriter(
        excel_buffer,
        engine="openpyxl",
    ) as writer:

        cleaned_df.to_excel(
            writer,
            index=False,
            sheet_name="CleanedData",
        )

        if cleaning_log:

            pd.DataFrame(
                cleaning_log
            ).to_excel(
                writer,
                index=False,
                sheet_name="CleaningLog",
            )

    excel_buffer.seek(0)

    st.download_button(
        label="⬇️ Download Excel",
        data=(
            excel_buffer.getvalue()
        ),
        file_name=(
            f"{original_name}"
            "_cleaned.xlsx"
        ),
        mime=(
            "application/vnd.openxmlformats-"
            "officedocument.spreadsheetml.sheet"
        ),
        width="stretch",
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "Data Cleaning & Quality Platform | "
    "Python • Pandas • Streamlit • Plotly • SQLite"
)