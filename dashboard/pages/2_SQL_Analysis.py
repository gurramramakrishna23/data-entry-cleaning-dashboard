import importlib
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import src.charts_3d as _charts_3d
import src.ui as _ui

importlib.reload(_charts_3d)
importlib.reload(_ui)

from src.charts_3d import (
    DARK_PALETTE,
    render_3d_data_explorer,
    style_plotly_fig,
)
from src.ui import (
    apply_premium_theme,
    make_display_safe,
    render_brand,
    render_hero,
    render_kpi_row,
    render_section_header,
    render_status_badge,
)


st.set_page_config(
    page_title="SQL Studio — DataFlow 3D",
    page_icon="🗄️",
    layout="wide",
)

apply_premium_theme()
render_brand("SQLite & 3D Query Studio")

render_hero(
    eyebrow="IN-MEMORY SQL STUDIO",
    title="Query Your Dataset",
    highlighted_title="with SQLite & 3D.",
    description=(
        "Run structured SQL queries directly against your active or cleaned dataset "
        "table (data), inspect schemas, and visualize query results in 2D or 3D."
    ),
)


def make_sql_safe_column_name(column):
    name = str(column).strip()
    for ch in (" ", "-", "/", "."):
        name = name.replace(ch, "_")
    return name


def prepare_sql_dataframe(df):
    sql_df = df.copy()
    new_columns = []
    used_names = {}

    for column in sql_df.columns:
        base_name = make_sql_safe_column_name(column) or "column"
        if base_name not in used_names:
            used_names[base_name] = 0
            final_name = base_name
        else:
            used_names[base_name] += 1
            final_name = f"{base_name}_{used_names[base_name]}"
        new_columns.append(final_name)

    sql_df.columns = new_columns

    for column in sql_df.columns:
        if sql_df[column].dtype == "object":
            non_null = sql_df[column].dropna()
            if not non_null.empty and non_null.map(type).nunique() > 1:
                sql_df[column] = sql_df[column].astype("string")

    return sql_df


def quote_identifier(identifier):
    return '"' + str(identifier).replace('"', '""') + '"'


def run_query(engine, query):
    try:
        with engine.connect() as connection:
            result = connection.execute(text(query))
            return pd.DataFrame(result.fetchall(), columns=result.keys())
    except Exception as error:
        st.error(f"SQL Error: {error}")
        return None


def get_table_schema(sql_df):
    rows = []
    for column in sql_df.columns:
        series = sql_df[column]
        if pd.api.types.is_integer_dtype(series):
            sql_type = "INTEGER"
        elif pd.api.types.is_float_dtype(series):
            sql_type = "REAL"
        elif pd.api.types.is_bool_dtype(series):
            sql_type = "BOOLEAN"
        else:
            sql_type = "TEXT"
        rows.append(
            {
                "Column": column,
                "Pandas Type": str(series.dtype),
                "SQL Type": sql_type,
                "Null Values": int(series.isnull().sum()),
                "Unique Values": int(series.nunique(dropna=True)),
            }
        )
    return pd.DataFrame(rows)


def build_missing_values_query(columns):
    expressions = [
        f"    SUM(CASE WHEN {quote_identifier(col)} IS NULL THEN 1 ELSE 0 END) AS {quote_identifier(col)}"
        for col in columns
    ]
    return "SELECT\n" + ",\n".join(expressions) + "\nFROM data;"


def build_numeric_summary_query(column):
    q = quote_identifier(column)
    return (
        f"SELECT\n"
        f"    COUNT({q}) AS count,\n"
        f"    MIN({q}) AS minimum,\n"
        f"    MAX({q}) AS maximum,\n"
        f"    AVG({q}) AS average,\n"
        f"    SUM({q}) AS total\n"
        f"FROM data;"
    )


def build_unique_values_query(column, limit=None):
    q = quote_identifier(column)
    limit_clause = f"\nLIMIT {int(limit)}" if limit else ""
    return (
        f"SELECT\n"
        f"    {q} AS value,\n"
        f"    COUNT(*) AS frequency\n"
        f"FROM data\n"
        f"GROUP BY {q}\n"
        f"ORDER BY frequency DESC{limit_clause};"
    )


def build_duplicate_query(columns):
    if not columns:
        return None
    quoted = ", ".join(quote_identifier(col) for col in columns)
    return (
        f"SELECT\n"
        f"    {quoted},\n"
        f"    COUNT(*) AS duplicate_count\n"
        f"FROM data\n"
        f"GROUP BY {quoted}\n"
        f"HAVING COUNT(*) > 1\n"
        f"ORDER BY duplicate_count DESC;"
    )


def render_bar_result(df, x_col, y_col, title):
    if df.empty:
        return
    plot_df = df.copy()
    plot_df[x_col] = plot_df[x_col].fillna("NULL").astype(str)
    fig = px.bar(
        plot_df,
        x=x_col,
        y=y_col,
        color=x_col,
        color_discrete_sequence=DARK_PALETTE,
    )
    fig.update_layout(showlegend=False)
    style_plotly_fig(fig, title=title, height=380)
    st.plotly_chart(fig, width="stretch")


if "original_df" not in st.session_state:
    st.warning("No dataset is currently loaded.")
    st.info(
        "Open the **Home** page, select the Demo Employee Dataset or upload your own CSV/XLSX file, then return here."
    )
    st.stop()

original_df = st.session_state["original_df"]
cleaned_df = st.session_state.get("cleaned_df")
dataset_name = st.session_state.get("dataset_name", "Current Dataset")

if cleaned_df is not None:
    analysis_mode = st.radio(
        "Choose dataset version for SQL table `data`",
        ["✨ Cleaned Dataset", "📄 Original Dataset"],
        horizontal=True,
    )
    analysis_df = cleaned_df.copy() if analysis_mode == "✨ Cleaned Dataset" else original_df.copy()
else:
    st.info("Cleaned dataset not generated yet—SQL queries run against the original dataset.")
    analysis_df = original_df.copy()

sql_df = prepare_sql_dataframe(analysis_df)
engine = create_engine("sqlite:///:memory:")
sql_df.to_sql("data", engine, if_exists="replace", index=False)

row_count = len(sql_df)
col_count = len(sql_df.columns)
num_count = len(sql_df.select_dtypes(include="number").columns)
missing_count = int(sql_df.isnull().sum().sum())

render_status_badge(f"SQLite Table `data` Ready · {dataset_name}")

render_kpi_row(
    [
        {"label": "SQL Rows", "value": f"{row_count:,}", "description": "Table: data", "icon": "▤"},
        {"label": "SQL Columns", "value": f"{col_count:,}", "description": "Normalized names", "icon": "▥"},
        {"label": "Numeric Fields", "value": f"{num_count:,}", "description": "Aggregatable", "icon": "∑"},
        {"label": "Missing Cells", "value": f"{missing_count:,}", "description": "NULL entries", "icon": "⚠"},
    ]
)

st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

if "sql_query_history" not in st.session_state:
    st.session_state["sql_query_history"] = []

tab_query, tab_schema, tab_examples = st.tabs(
    ["🔎 SQL Workbench", "🧱 Schema & Preview", "💡 SQL Cheat Sheet"]
)

with tab_schema:
    render_section_header("SQL Table Schema (`data`)", "Column names normalized for SQLite")
    st.dataframe(get_table_schema(sql_df), width="stretch", hide_index=True)

    render_section_header("Sample Rows", "First 10 records in table `data`")
    preview_result = run_query(engine, "SELECT * FROM data LIMIT 10;")
    if preview_result is not None:
        st.dataframe(make_display_safe(preview_result), width="stretch", hide_index=True)

with tab_query:
    render_section_header("Run Preset or Custom SQL Analytics", "Results update immediately")

    selected_analysis = st.selectbox(
        "Choose analysis mode",
        [
            "Custom SQL Query",
            "Total Rows",
            "Missing Values",
            "Column Statistics",
            "Unique Values",
            "Duplicate Groups",
            "Top Values",
        ],
    )

    if selected_analysis == "Total Rows":
        query = "SELECT COUNT(*) AS total_rows FROM data;"
        st.code(query, language="sql")
        result = run_query(engine, query)
        if result is not None:
            st.metric("Total Rows", f"{int(result.iloc[0, 0]):,}")
            st.dataframe(result, width="stretch", hide_index=True)

    elif selected_analysis == "Missing Values":
        query = build_missing_values_query(sql_df.columns)
        st.code(query, language="sql")
        result = run_query(engine, query)
        if result is not None:
            st.dataframe(result, width="stretch", hide_index=True)
            if not result.empty:
                values = result.iloc[0]
                chart_df = pd.DataFrame(
                    {"Column": values.index, "Missing Values": [int(v) for v in values.values]}
                )
                chart_df = chart_df[chart_df["Missing Values"] > 0]
                if not chart_df.empty:
                    render_bar_result(chart_df, "Column", "Missing Values", "Missing Values per Column")
                else:
                    st.success("No missing values found.")

    elif selected_analysis == "Column Statistics":
        numeric_cols = sql_df.select_dtypes(include="number").columns.tolist()
        if not numeric_cols:
            st.info("No numeric columns available.")
        else:
            selected_col = st.selectbox("Select numeric column", numeric_cols)
            query = build_numeric_summary_query(selected_col)
            st.code(query, language="sql")
            result = run_query(engine, query)
            if result is not None:
                st.dataframe(result, width="stretch", hide_index=True)
                if not result.empty and pd.notna(result["average"].iloc[0]):
                    st.metric(f"Average {selected_col}", f"{result['average'].iloc[0]:,.2f}")

    elif selected_analysis == "Unique Values":
        selected_col = st.selectbox("Select column", sql_df.columns.tolist())
        query = build_unique_values_query(selected_col)
        st.code(query, language="sql")
        result = run_query(engine, query)
        if result is not None:
            st.dataframe(make_display_safe(result), width="stretch", hide_index=True)
            render_bar_result(result.head(20), "value", "frequency", f"Top Unique Values: {selected_col}")

    elif selected_analysis == "Duplicate Groups":
        default_cols = sql_df.columns.tolist()[:5]
        selected_cols = st.multiselect(
            "Columns to check for duplicates",
            sql_df.columns.tolist(),
            default=default_cols,
        )
        if not selected_cols:
            st.info("Select at least one column.")
        else:
            query = build_duplicate_query(selected_cols)
            st.code(query, language="sql")
            result = run_query(engine, query)
            if result is not None:
                if result.empty:
                    st.success("No duplicate groups found for the selected columns.")
                else:
                    st.warning(f"{len(result):,} duplicate group(s) found.")
                    st.dataframe(make_display_safe(result), width="stretch", hide_index=True)

    elif selected_analysis == "Top Values":
        selected_col = st.selectbox("Select column", sql_df.columns.tolist())
        limit = st.slider("Number of values", min_value=5, max_value=50, value=10)
        query = build_unique_values_query(selected_col, limit=limit)
        st.code(query, language="sql")
        result = run_query(engine, query)
        if result is not None:
            st.dataframe(make_display_safe(result), width="stretch", hide_index=True)
            render_bar_result(result, "value", "frequency", f"Top {limit} Values in {selected_col}")

    elif selected_analysis == "Custom SQL Query":
        st.info("Query table **`data`** directly using standard SQLite syntax.")
        custom_query = st.text_area(
            "Enter SQL",
            value="SELECT *\nFROM data\nLIMIT 25;",
            height=170,
            label_visibility="collapsed",
        )
        if st.button("▶️ Run SQL Query", type="primary", width="stretch"):
            if not custom_query.strip():
                st.warning("Please enter a SQL query.")
            else:
                result = run_query(engine, custom_query)
                if result is not None:
                    st.session_state["last_sql_result"] = result
                    st.session_state["sql_query_history"] = (
                        [custom_query.strip()] + st.session_state["sql_query_history"]
                    )[:10]

        if "last_sql_result" in st.session_state:
            result = st.session_state["last_sql_result"]
            st.success(f"Query returned {len(result):,} row(s).")
            st.dataframe(make_display_safe(result), width="stretch", hide_index=True)

            if not result.empty and not result.select_dtypes(include="number").empty:
                with st.expander("🧊 Visualize Query Result in 3D", expanded=False):
                    render_3d_data_explorer(result, key_prefix="sql_res")

    if st.session_state["sql_query_history"]:
        with st.expander("🕘 Recent Query History", expanded=False):
            for idx, q in enumerate(st.session_state["sql_query_history"], start=1):
                st.caption(f"Query {idx}")
                st.code(q, language="sql")

with tab_examples:
    example_tabs = st.tabs(["Basic", "Filtering", "Grouping", "Sorting", "Aggregations"])
    snippets = [
        "-- View rows\nSELECT * FROM data LIMIT 10;\n\n-- Count rows\nSELECT COUNT(*) AS total_rows FROM data;",
        "-- Filter records\nSELECT * FROM data WHERE column_name = 'value';\n\n-- Pattern match\nSELECT * FROM data WHERE column_name LIKE '%text%';",
        "-- Group records\nSELECT column_name, COUNT(*) AS total\nFROM data\nGROUP BY column_name\nORDER BY total DESC;",
        "-- Top records\nSELECT * FROM data ORDER BY column_name DESC LIMIT 10;",
        "-- Summary statistics\nSELECT COUNT(*) AS total, AVG(column_name) AS average, MIN(column_name) AS minimum, MAX(column_name) AS maximum FROM data;",
    ]
    for tab, snippet in zip(example_tabs, snippets):
        with tab:
            st.code(snippet, language="sql")

st.markdown("---")
st.caption("DataFlow 3D SQL Studio · SQLite • SQLAlchemy • Pandas • Plotly 3D")
