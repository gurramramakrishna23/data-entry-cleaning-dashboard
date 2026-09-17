import sys
from pathlib import Path

import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text


# ============================================================
# PROJECT SETUP
# ============================================================

PROJECT_ROOT = (
    Path(__file__).resolve().parent.parent.parent
)

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SQL Analysis",
    page_icon="🗄️",
    layout="wide",
)


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def make_sql_safe_column_name(column):
    """
    Convert a DataFrame column name into a SQL-friendly name.
    """

    name = str(column).strip()

    name = (
        name
        .replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
        .replace(".", "_")
    )

    return name


def prepare_sql_dataframe(df):
    """
    Create a SQL-safe copy of the dataset.
    """

    sql_df = df.copy()

    new_columns = []
    used_names = {}

    for column in sql_df.columns:

        base_name = make_sql_safe_column_name(
            column
        )

        if not base_name:
            base_name = "column"

        if base_name not in used_names:

            used_names[base_name] = 0
            final_name = base_name

        else:

            used_names[base_name] += 1

            final_name = (
                f"{base_name}_{used_names[base_name]}"
            )

        new_columns.append(final_name)

    sql_df.columns = new_columns

    # Convert mixed object columns to strings
    # so SQLite can store them safely.
    for column in sql_df.columns:

        if sql_df[column].dtype == "object":

            non_null = (
                sql_df[column]
                .dropna()
            )

            if non_null.empty:
                continue

            python_types = (
                non_null
                .map(type)
                .nunique()
            )

            if python_types > 1:

                sql_df[column] = (
                    sql_df[column]
                    .astype("string")
                )

    return sql_df


def quote_identifier(identifier):
    """
    Safely quote a SQLite column name.
    """

    return (
        '"'
        + str(identifier).replace(
            '"',
            '""',
        )
        + '"'
    )


def run_query(engine, query):
    """
    Execute a SQL query and return a DataFrame.
    """

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text(query)
            )

            rows = result.fetchall()

            columns = result.keys()

            return pd.DataFrame(
                rows,
                columns=columns,
            )

    except Exception as error:

        st.error(
            f"❌ SQL Error: {error}"
        )

        return None


def get_table_schema(sql_df):
    """
    Create a schema description for the SQL table.
    """

    rows = []

    for column in sql_df.columns:

        series = sql_df[column]

        if pd.api.types.is_integer_dtype(
            series
        ):
            sql_type = "INTEGER"

        elif pd.api.types.is_float_dtype(
            series
        ):
            sql_type = "REAL"

        elif pd.api.types.is_bool_dtype(
            series
        ):
            sql_type = "BOOLEAN"

        else:
            sql_type = "TEXT"

        rows.append(
            {
                "Column": column,
                "Pandas Type": str(
                    series.dtype
                ),
                "SQL Type": sql_type,
                "Null Values": int(
                    series.isnull().sum()
                ),
                "Unique Values": int(
                    series.nunique(
                        dropna=True
                    )
                ),
            }
        )

    return pd.DataFrame(rows)


def build_missing_values_query(columns):
    """
    Build SQL query for missing values.
    """

    expressions = []

    for column in columns:

        quoted = quote_identifier(
            column
        )

        expressions.append(
            f"""
            SUM(
                CASE
                    WHEN {quoted} IS NULL
                    THEN 1
                    ELSE 0
                END
            ) AS {quoted}
            """
        )

    query = (
        "SELECT\n"
        + ",\n".join(expressions)
        + "\nFROM data;"
    )

    return query


def build_numeric_summary_query(column):
    """
    Build SQL query for numeric statistics.
    """

    quoted = quote_identifier(
        column
    )

    return f"""
SELECT
    COUNT({quoted}) AS count,
    MIN({quoted}) AS minimum,
    MAX({quoted}) AS maximum,
    AVG({quoted}) AS average,
    SUM({quoted}) AS total
FROM data;
"""


def build_unique_values_query(column):
    """
    Build SQL query for unique values.
    """

    quoted = quote_identifier(
        column
    )

    return f"""
SELECT
    {quoted} AS value,
    COUNT(*) AS frequency
FROM data
GROUP BY {quoted}
ORDER BY frequency DESC;
"""


def build_duplicate_query(columns):
    """
    Build SQL query for duplicate groups.
    """

    if not columns:
        return None

    quoted_columns = [
        quote_identifier(column)
        for column in columns
    ]

    group_by = ", ".join(
        quoted_columns
    )

    select_columns = ", ".join(
        quoted_columns
    )

    return f"""
SELECT
    {select_columns},
    COUNT(*) AS duplicate_count
FROM data
GROUP BY {group_by}
HAVING COUNT(*) > 1
ORDER BY duplicate_count DESC;
"""


# ============================================================
# HEADER
# ============================================================

st.title(
    "🗄️ SQL Analysis Workspace"
)

st.markdown(
    """
    Analyze your current dataset using **SQL + SQLite**.

    The selected dataset is loaded into a temporary SQLite
    table called **data**.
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
        Go to the **Home page**, select the Demo Employee
        Dataset or upload your own CSV/XLSX file, then return
        to this page.
        """
    )

    st.stop()


original_df = (
    st.session_state["original_df"]
)

cleaned_df = (
    st.session_state.get(
        "cleaned_df"
    )
)

dataset_name = (
    st.session_state.get(
        "dataset_name",
        "Current Dataset",
    )
)


# ============================================================
# DATA VERSION
# ============================================================

st.success(
    f"📁 Dataset: **{dataset_name}**"
)

if cleaned_df is not None:

    analysis_mode = st.radio(
        "Choose dataset version",
        [
            "✨ Cleaned Dataset",
            "📄 Original Dataset",
        ],
        horizontal=True,
    )

    if (
        analysis_mode
        == "✨ Cleaned Dataset"
    ):

        analysis_df = cleaned_df.copy()

    else:

        analysis_df = original_df.copy()

else:

    st.info(
        "ℹ️ A cleaned dataset is not available yet. "
        "SQL analysis will use the original dataset."
    )

    analysis_df = original_df.copy()


# ============================================================
# PREPARE SQL DATASET
# ============================================================

sql_df = prepare_sql_dataframe(
    analysis_df
)


# ============================================================
# CREATE TEMPORARY SQLITE DATABASE
# ============================================================

engine = create_engine(
    "sqlite:///:memory:"
)

sql_df.to_sql(
    "data",
    engine,
    if_exists="replace",
    index=False,
)


# ============================================================
# CALCULATE DATASET METRICS
# ============================================================

row_count = len(sql_df)

column_count = len(
    sql_df.columns
)

numeric_column_count = len(
    sql_df
    .select_dtypes(
        include="number"
    )
    .columns
)

missing_cell_count = int(
    sql_df
    .isnull()
    .sum()
    .sum()
)


# ============================================================
# DATASET INFORMATION
# ============================================================

st.markdown("---")

st.subheader(
    "📊 SQL Dataset Overview"
)

col1, col2, col3, col4 = (
    st.columns(4)
)

with col1:

    st.metric(
        "Rows",
        f"{row_count:,}",
    )

with col2:

    st.metric(
        "Columns",
        f"{column_count:,}",
    )

with col3:

    st.metric(
        "Numeric Columns",
        f"{numeric_column_count:,}",
    )

with col4:

    st.metric(
        "Missing Cells",
        f"{missing_cell_count:,}",
    )


# ============================================================
# SQL SCHEMA
# ============================================================

st.markdown("---")

st.subheader(
    "🧱 SQL Table Schema"
)

schema_df = get_table_schema(
    sql_df
)

st.dataframe(
    schema_df,
    width="stretch",
    hide_index=True,
)

st.caption(
    "SQL table name: data"
)


# ============================================================
# SQL TABLE PREVIEW
# ============================================================

with st.expander(
    "👀 Preview SQL Table",
    expanded=False,
):

    preview_query = """
SELECT *
FROM data
LIMIT 10;
"""

    st.code(
        preview_query,
        language="sql",
    )

    preview_result = run_query(
        engine,
        preview_query,
    )

    if preview_result is not None:

        st.dataframe(
            preview_result,
            width="stretch",
            hide_index=True,
        )


# ============================================================
# QUERY HISTORY
# ============================================================

if "sql_query_history" not in st.session_state:

    st.session_state[
        "sql_query_history"
    ] = []


# ============================================================
# SQL ANALYTICS
# ============================================================

st.markdown("---")

st.subheader(
    "🔎 SQL Analytics"
)

analysis_options = [
    "Total Rows",
    "Missing Values",
    "Column Statistics",
    "Unique Values",
    "Duplicate Groups",
    "Top Values",
    "Custom SQL Query",
]

selected_analysis = st.selectbox(
    "Choose an analysis",
    analysis_options,
)


# ============================================================
# TOTAL ROWS
# ============================================================

if selected_analysis == "Total Rows":

    query = """
SELECT
    COUNT(*) AS total_rows
FROM data;
"""

    st.code(
        query,
        language="sql",
    )

    result = run_query(
        engine,
        query,
    )

    if result is not None:

        total_rows = int(
            result.iloc[0, 0]
        )

        st.metric(
            "Total Rows",
            f"{total_rows:,}",
        )

        st.dataframe(
            result,
            width="stretch",
            hide_index=True,
        )


# ============================================================
# MISSING VALUES
# ============================================================

elif selected_analysis == "Missing Values":

    query = build_missing_values_query(
        sql_df.columns
    )

    st.code(
        query,
        language="sql",
    )

    result = run_query(
        engine,
        query,
    )

    if result is not None:

        st.dataframe(
            result,
            width="stretch",
            hide_index=True,
        )

        if not result.empty:

            values = result.iloc[0]

            chart_df = pd.DataFrame(
                {
                    "Column": values.index,
                    "Missing Values": [
                        int(value)
                        for value in values.values
                    ],
                }
            )

            chart_df = chart_df[
                chart_df[
                    "Missing Values"
                ]
                > 0
            ]

            if not chart_df.empty:

                st.bar_chart(
                    chart_df.set_index(
                        "Column"
                    )
                )

            else:

                st.success(
                    "✅ No missing values found."
                )


# ============================================================
# COLUMN STATISTICS
# ============================================================

elif selected_analysis == "Column Statistics":

    numeric_columns = (
        sql_df
        .select_dtypes(
            include="number"
        )
        .columns
        .tolist()
    )

    if not numeric_columns:

        st.info(
            "No numeric columns are available."
        )

    else:

        selected_column = (
            st.selectbox(
                "Select numeric column",
                numeric_columns,
            )
        )

        query = (
            build_numeric_summary_query(
                selected_column
            )
        )

        st.code(
            query,
            language="sql",
        )

        result = run_query(
            engine,
            query,
        )

        if result is not None:

            st.dataframe(
                result,
                width="stretch",
                hide_index=True,
            )

            if not result.empty:

                average = result[
                    "average"
                ].iloc[0]

                if pd.notna(
                    average
                ):

                    st.metric(
                        f"Average {selected_column}",
                        f"{average:,.2f}",
                    )


# ============================================================
# UNIQUE VALUES
# ============================================================

elif selected_analysis == "Unique Values":

    selected_column = (
        st.selectbox(
            "Select column",
            sql_df.columns.tolist(),
        )
    )

    query = (
        build_unique_values_query(
            selected_column
        )
    )

    st.code(
        query,
        language="sql",
    )

    result = run_query(
        engine,
        query,
    )

    if result is not None:

        st.dataframe(
            result,
            width="stretch",
            hide_index=True,
        )

        if not result.empty:

            chart_result = (
                result.head(20)
            )

            st.bar_chart(
                chart_result.set_index(
                    "value"
                )[
                    "frequency"
                ]
            )


# ============================================================
# DUPLICATE GROUPS
# ============================================================

elif selected_analysis == "Duplicate Groups":

    selected_columns = st.multiselect(
        "Select columns to compare",
        sql_df.columns.tolist(),
        default=(
            sql_df.columns.tolist()
            if len(sql_df.columns) <= 5
            else sql_df.columns.tolist()[:5]
        ),
    )

    if not selected_columns:

        st.info(
            "Select at least one column."
        )

    else:

        query = (
            build_duplicate_query(
                selected_columns
            )
        )

        st.code(
            query,
            language="sql",
        )

        result = run_query(
            engine,
            query,
        )

        if result is not None:

            if result.empty:

                st.success(
                    "✅ No duplicate groups found "
                    "for the selected columns."
                )

            else:

                duplicate_group_count = (
                    len(result)
                )

                st.warning(
                    f"⚠️ {duplicate_group_count:,} "
                    "duplicate group(s) found."
                )

                st.dataframe(
                    result,
                    width="stretch",
                    hide_index=True,
                )


# ============================================================
# TOP VALUES
# ============================================================

elif selected_analysis == "Top Values":

    selected_column = (
        st.selectbox(
            "Select column",
            sql_df.columns.tolist(),
        )
    )

    limit = st.slider(
        "Number of values",
        min_value=5,
        max_value=50,
        value=10,
    )

    quoted_column = quote_identifier(
        selected_column
    )

    query = f"""
SELECT
    {quoted_column} AS value,
    COUNT(*) AS frequency
FROM data
GROUP BY {quoted_column}
ORDER BY frequency DESC
LIMIT {limit};
"""

    st.code(
        query,
        language="sql",
    )

    result = run_query(
        engine,
        query,
    )

    if result is not None:

        st.dataframe(
            result,
            width="stretch",
            hide_index=True,
        )

        if not result.empty:

            st.bar_chart(
                result.set_index(
                    "value"
                )[
                    "frequency"
                ]
            )


# ============================================================
# CUSTOM SQL QUERY
# ============================================================

elif selected_analysis == "Custom SQL Query":

    st.info(
        """
        💡 Write SQL using the table name **data**.

        Available columns are shown in the schema above.
        """
    )

    st.markdown(
        "### SQL Query"
    )

    custom_query = st.text_area(
        "Enter SQL",
        value=(
            "SELECT *\n"
            "FROM data\n"
            "LIMIT 10;"
        ),
        height=220,
        label_visibility="collapsed",
    )

    run_sql = st.button(
        "▶️ Run SQL Query",
        type="primary",
        width="stretch",
    )

    if run_sql:

        if not custom_query.strip():

            st.warning(
                "Please enter a SQL query."
            )

        else:

            st.code(
                custom_query,
                language="sql",
            )

            result = run_query(
                engine,
                custom_query,
            )

            if result is not None:

                result_row_count = len(
                    result
                )

                st.success(
                    f"✅ Query returned "
                    f"{result_row_count:,} row(s)."
                )

                st.dataframe(
                    result,
                    width="stretch",
                    hide_index=True,
                )

                # Add query to history
                st.session_state[
                    "sql_query_history"
                ].insert(
                    0,
                    custom_query.strip(),
                )

                # Keep latest 10 queries
                st.session_state[
                    "sql_query_history"
                ] = (
                    st.session_state[
                        "sql_query_history"
                    ][:10]
                )


# ============================================================
# QUERY HISTORY
# ============================================================

if st.session_state[
    "sql_query_history"
]:

    st.markdown("---")

    st.subheader(
        "🕘 Query History"
    )

    for index, query in enumerate(
        st.session_state[
            "sql_query_history"
        ],
        start=1,
    ):

        with st.expander(
            f"Query {index}"
        ):

            st.code(
                query,
                language="sql",
            )


# ============================================================
# SQL EXAMPLES
# ============================================================

st.markdown("---")

st.subheader(
    "💡 SQL Examples"
)

example_tabs = st.tabs(
    [
        "Basic",
        "Filtering",
        "Grouping",
        "Sorting",
        "Aggregations",
    ]
)


# ============================================================
# BASIC EXAMPLES
# ============================================================

with example_tabs[0]:

    st.code(
        """-- View rows
SELECT *
FROM data
LIMIT 10;

-- Count rows
SELECT COUNT(*) AS total_rows
FROM data;

-- Count non-null values
SELECT COUNT(column_name)
FROM data;
""",
        language="sql",
    )


# ============================================================
# FILTERING EXAMPLES
# ============================================================

with example_tabs[1]:

    st.code(
        """-- Filter records
SELECT *
FROM data
WHERE column_name = 'value';

-- Multiple conditions
SELECT *
FROM data
WHERE column_name = 'value'
AND another_column > 100;

-- Pattern matching
SELECT *
FROM data
WHERE column_name LIKE '%text%';
""",
        language="sql",
    )


# ============================================================
# GROUPING EXAMPLES
# ============================================================

with example_tabs[2]:

    st.code(
        """-- Group records
SELECT
    column_name,
    COUNT(*) AS total
FROM data
GROUP BY column_name;

-- Group and filter
SELECT
    column_name,
    COUNT(*) AS total
FROM data
GROUP BY column_name
HAVING COUNT(*) > 1;
""",
        language="sql",
    )


# ============================================================
# SORTING EXAMPLES
# ============================================================

with example_tabs[3]:

    st.code(
        """-- Ascending
SELECT *
FROM data
ORDER BY column_name ASC;

-- Descending
SELECT *
FROM data
ORDER BY column_name DESC;

-- Top 5
SELECT *
FROM data
ORDER BY column_name DESC
LIMIT 5;
""",
        language="sql",
    )


# ============================================================
# AGGREGATION EXAMPLES
# ============================================================

with example_tabs[4]:

    st.code(
        """-- Average
SELECT AVG(column_name)
FROM data;

-- Minimum
SELECT MIN(column_name)
FROM data;

-- Maximum
SELECT MAX(column_name)
FROM data;

-- Total
SELECT SUM(column_name)
FROM data;

-- Multiple statistics
SELECT
    COUNT(*) AS total,
    AVG(column_name) AS average,
    MIN(column_name) AS minimum,
    MAX(column_name) AS maximum
FROM data;
""",
        language="sql",
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.caption(
    "SQL Analysis Workspace | "
    "SQLite • SQLAlchemy • Pandas"
)