import importlib
import io
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import src.charts_3d as _charts_3d
import src.ui as _ui

importlib.reload(_charts_3d)
importlib.reload(_ui)

from src.charts_3d import (
    create_3d_before_after_chart,
    create_3d_column_health_chart,
    create_issue_bar_chart,
    render_3d_data_explorer,
    render_numeric_and_categorical_charts,
)
from src.data_cleaner import clean_dataset
from src.data_inspector import (
    detect_data_quality_issues,
    detect_duplicate_groups,
    get_column_profile,
)
from src.data_quality_report import (
    calculate_quality_score,
    generate_report,
    get_quality_label,
)
from src.file_loader import get_dataset_summary, load_dataset, validate_dataset
from src.ui import (
    apply_premium_theme,
    make_display_safe,
    render_brand,
    render_hero,
    render_kpi_row,
    render_section_header,
    render_status_badge,
    render_workflow_cards,
)


st.set_page_config(
    page_title="DataFlow 3D — Data Cleaning & Quality Platform",
    page_icon="🧊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_premium_theme()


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


# ============================================================
# SIDEBAR & HERO
# ============================================================

render_brand("3D Data Quality Studio")

render_hero(
    eyebrow="DATAFLOW 3D PLATFORM",
    title="Clean, Inspect & Explore",
    highlighted_title="in Interactive 3D.",
    description=(
        "Upload CSV or Excel datasets to profile schema health in 3D space, "
        "auto-clean anomalies, run in-memory SQL analytics, and export "
        "production-ready files."
    ),
    pills=[
        "3D Quality Landscape",
        "Auto Data Cleaning",
        "Multi-Axis 3D Explorer",
        "SQLite Studio",
        "CSV & XLSX Export",
    ],
)

with st.sidebar:
    st.subheader("Dataset Source")
    mode_options = [
        "🎯 Demo Employee Dataset",
        "📤 Upload Your Own Dataset",
    ]
    saved_mode = st.session_state.get("dataset_mode_choice", mode_options[0])
    dataset_mode = st.radio(
        "Choose input source",
        mode_options,
        index=mode_options.index(saved_mode) if saved_mode in mode_options else 0,
    )
    st.session_state["dataset_mode_choice"] = dataset_mode
    st.markdown("---")
    st.caption("Supported Formats: CSV, Excel (.xlsx)")

if dataset_mode == "🎯 Demo Employee Dataset":
    demo_file = PROJECT_ROOT / "data" / "raw" / "employee_data.xlsx"
    if not demo_file.exists():
        st.error("Demo dataset not found.")
        st.code(str(demo_file))
        st.stop()

    try:
        df = pd.read_excel(demo_file)
        dataset_name = "Demo Employee Dataset"
        source_filename = demo_file.name
    except Exception as error:
        st.error(f"Unable to load demo dataset: {error}")
        st.stop()

    st.sidebar.success("Demo dataset loaded")
    st.sidebar.caption(
        "Contains intentional missing cells, duplicates, and invalid emails for testing."
    )
else:
    uploaded_file = st.sidebar.file_uploader(
        "Upload your raw dataset",
        type=["csv", "xlsx"],
        help="Upload a CSV or Excel file for 3D inspection and cleaning.",
    )

    if uploaded_file is not None:
        try:
            df = load_dataset(uploaded_file)
            dataset_name = uploaded_file.name
            source_filename = uploaded_file.name
            st.session_state["uploaded_raw_df"] = df
            st.session_state["uploaded_raw_name"] = uploaded_file.name
        except ValueError as error:
            st.error(str(error))
            st.stop()
    elif "uploaded_raw_df" in st.session_state:
        df = st.session_state["uploaded_raw_df"]
        dataset_name = st.session_state.get("uploaded_raw_name", "Uploaded Dataset")
        source_filename = dataset_name
    else:
        st.info("Upload a CSV or Excel file in the sidebar—or select the Demo Dataset—to begin.")
        render_section_header(
            "How the 3D Workspace Flows",
            "Four automated stages from raw spreadsheet to SQL-ready export",
        )
        render_workflow_cards(
            [
                {
                    "step": "01 / UPLOAD",
                    "title": "Ingest CSV or Excel",
                    "desc": "Automatic format parsing, validation, and type detection.",
                },
                {
                    "step": "02 / 3D HEALTH",
                    "title": "Rotate Column Metrics",
                    "desc": "Inspect completeness, uniqueness, and missing clusters in 3D.",
                },
                {
                    "step": "03 / CLEAN",
                    "title": "One-Click Repair",
                    "desc": "Standardize headers, deduplicate, fix emails, and log every step.",
                },
                {
                    "step": "04 / EXPLORE & SQL",
                    "title": "3D Plots & Export",
                    "desc": "Explore multi-axis 3D scatter views, query with SQL, and download.",
                },
            ]
        )
        st.stop()

    st.sidebar.success(f"Loaded: {source_filename}")

is_valid, validation_message = validate_dataset(df)
if not is_valid:
    st.error(validation_message)
    st.stop()

current_dataset_key = f"{dataset_mode}|{source_filename}|{len(df)}|{len(df.columns)}"
if st.session_state.get("dataset_key") not in (None, current_dataset_key):
    clear_cleaning_state()

st.session_state["dataset_key"] = current_dataset_key
st.session_state["original_df"] = df
st.session_state["dataset_name"] = dataset_name

summary = get_dataset_summary(df)
quality_score = calculate_quality_score(df)
quality_label = get_quality_label(quality_score)
issues = detect_data_quality_issues(df)
potential_duplicates = detect_duplicate_groups(df)

render_status_badge(
    f"Active Dataset: {dataset_name} · {summary['rows']:,} rows × {summary['columns']:,} columns"
)

render_kpi_row(
    [
        {
            "label": "Total Rows",
            "value": f"{summary['rows']:,}",
            "description": "Loaded records",
            "icon": "▤",
        },
        {
            "label": "Columns",
            "value": f"{summary['columns']:,}",
            "description": f"{summary['numeric_columns']} numeric · {summary['text_columns']} text",
            "icon": "▥",
        },
        {
            "label": "Missing Values",
            "value": f"{summary['missing_values']:,}",
            "description": "Null or blank cells",
            "icon": "⚠",
        },
        {
            "label": "Duplicate Rows",
            "value": f"{summary['duplicate_rows']:,}",
            "description": f"{len(potential_duplicates)} potential matches",
            "icon": "⧉",
        },
        {
            "label": "Quality Score",
            "value": f"{quality_score}/100",
            "description": quality_label,
            "icon": "✦",
        },
    ]
)

st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

tab_overview, tab_audit, tab_clean, tab_explore, tab_export = st.tabs(
    [
        "📊 Overview & 3D Health",
        "⚠️ Quality Audit",
        "🧹 Clean & Compare",
        "🧊 3D Explorer & Charts",
        "📄 Report & Export",
    ]
)

# ============================================================
# TAB 1: OVERVIEW & 3D HEALTH
# ============================================================

with tab_overview:
    render_section_header(
        "Dataset Quality Score & 3D Column Landscape",
        "Drag, zoom, and hover each 3D column node to inspect completeness and uniqueness",
    )

    score_col, bar_col = st.columns([1, 2.2])
    with score_col:
        st.metric("Current Quality Score", f"{quality_score}/100", delta=quality_label)
    with bar_col:
        st.progress(quality_score / 100)
        if quality_score >= 90:
            st.success("Your dataset is in excellent condition.")
        elif quality_score >= 75:
            st.info("Generally clean, with a few targeted improvements available.")
        elif quality_score >= 50:
            st.warning("Cleaning is recommended before running analytics.")
        else:
            st.error("Dataset contains significant quality issues—run Auto Cleaning.")

    health_3d_fig = create_3d_column_health_chart(df)
    if health_3d_fig is not None:
        st.plotly_chart(health_3d_fig, width="stretch")

    view_raw, view_profile = st.tabs(["📄 Raw Dataset Preview", "🔍 Column Profile"])
    with view_raw:
        st.dataframe(make_display_safe(df), width="stretch", hide_index=True)
    with view_profile:
        st.dataframe(
            make_display_safe(get_column_profile(df)),
            width="stretch",
            hide_index=True,
        )

# ============================================================
# TAB 2: QUALITY AUDIT
# ============================================================

with tab_audit:
    render_section_header(
        "Detected Data Quality Issues",
        "Automated scan for missing cells, exact/fuzzy duplicates, invalid emails, and whitespace",
    )

    if issues:
        issue_counts = [
            ("Missing", "Missing Values", "🕳️"),
            ("Duplicates", "Duplicate Rows", "📑"),
            ("Potential Dupes", "Potential Duplicates", "🔎"),
            ("Invalid Emails", "Invalid Email", "✉️"),
            ("Whitespace", "Extra Whitespace", "␣"),
        ]
        render_kpi_row(
            [
                {
                    "label": label,
                    "value": sum(item["issue"] == key for item in issues),
                    "description": key,
                    "icon": icon,
                }
                for label, key, icon in issue_counts
            ]
        )

        st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)
        chart_col, table_col = st.columns([1.05, 1.25])
        with chart_col:
            issue_fig = create_issue_bar_chart(issues)
            if issue_fig is not None:
                st.plotly_chart(issue_fig, width="stretch")
        with table_col:
            st.dataframe(pd.DataFrame(issues), width="stretch", hide_index=True)
    else:
        st.success("No common data-quality issues were detected.")

    st.markdown("---")
    render_section_header(
        "Potential Duplicate Records",
        "Flagged for human review—never deleted automatically",
    )
    if potential_duplicates.empty:
        st.success("No potential duplicate records were detected.")
    else:
        st.warning(
            f"{len(potential_duplicates)} record(s) share matching non-ID attributes."
        )
        st.dataframe(
            make_display_safe(potential_duplicates),
            width="stretch",
            hide_index=True,
        )

# ============================================================
# TAB 3: CLEAN & COMPARE
# ============================================================

with tab_clean:
    render_section_header(
        "Automated Cleaning Pipeline",
        "Column names → duplicates → whitespace → numbers → dates → booleans → categories → emails → nulls",
    )

    if st.button("🚀 Clean Dataset Now", type="primary", width="stretch"):
        with st.spinner("Inspecting and cleaning dataset..."):
            cleaned_df, cleaning_log = clean_dataset(df)
        st.session_state["cleaned_df"] = cleaned_df
        st.session_state["cleaning_log"] = cleaning_log
        st.session_state["original_df"] = df
        st.session_state["dataset_name"] = dataset_name
        st.success("Dataset cleaning completed successfully!")

    if "cleaned_df" in st.session_state:
        cleaned_df = st.session_state["cleaned_df"]
        cleaning_log = st.session_state.get("cleaning_log", [])
        original_df = st.session_state["original_df"]

        cleaned_score = calculate_quality_score(cleaned_df)
        cleaned_label = get_quality_label(cleaned_score)

        before_missing = int(original_df.isnull().sum().sum())
        after_missing = int(cleaned_df.isnull().sum().sum())
        before_dups = int(original_df.duplicated().sum())
        after_dups = int(cleaned_df.duplicated().sum())

        c1, c2, c3, c4 = st.columns(4)
        c1.metric(
            "Quality Score",
            f"{cleaned_score}/100",
            delta=cleaned_score - quality_score,
        )
        c2.metric("Rows", f"{len(cleaned_df):,}", delta=len(cleaned_df) - len(original_df))
        c3.metric("Missing Cells", f"{after_missing:,}", delta=after_missing - before_missing)
        c4.metric("Duplicates", f"{after_dups:,}", delta=after_dups - before_dups)
        st.caption(f"Cleaned Status: **{cleaned_label}**")

        comp_3d_fig = create_3d_before_after_chart(original_df, cleaned_df)
        st.plotly_chart(comp_3d_fig, width="stretch")

        sub_cleaned, sub_log = st.tabs(["✨ Cleaned Dataset", "📋 Operations Log"])
        with sub_cleaned:
            st.dataframe(make_display_safe(cleaned_df), width="stretch", hide_index=True)
        with sub_log:
            if cleaning_log:
                st.dataframe(pd.DataFrame(cleaning_log), width="stretch", hide_index=True)
            else:
                st.info("No cleaning transformations were needed.")
    else:
        st.info("Click **Clean Dataset Now** above to generate cleaned results and 3D comparisons.")

# ============================================================
# TAB 4: 3D EXPLORER & CHARTS
# ============================================================

with tab_explore:
    render_section_header(
        "Interactive 3D Multi-Axis Explorer",
        "Rotate, zoom, and color-code records across numeric and categorical dimensions",
    )

    if "cleaned_df" in st.session_state:
        explore_source = st.radio(
            "Dataset version to visualize",
            ["✨ Cleaned Dataset", "📄 Original Dataset"],
            horizontal=True,
            key="home_explore_version",
        )
        active_plot_df = (
            st.session_state["cleaned_df"]
            if explore_source == "✨ Cleaned Dataset"
            else df
        )
    else:
        active_plot_df = df

    render_3d_data_explorer(active_plot_df, key_prefix="home")

    st.markdown("---")
    render_section_header(
        "2D Feature Distributions",
        "Inspect individual numeric histograms and categorical frequencies",
    )
    render_numeric_and_categorical_charts(active_plot_df, key_prefix="home")

# ============================================================
# TAB 5: REPORT & EXPORT
# ============================================================

with tab_export:
    render_section_header(
        "Quality Report & Export Studio",
        "Generate an audit summary or download the cleaned dataset as CSV or Excel",
    )

    if st.button("📄 Generate Quality Report", width="stretch"):
        with st.spinner("Generating quality report..."):
            report = generate_report(
                df=df,
                dataset_name=dataset_name,
                cleaning_log=st.session_state.get("cleaning_log"),
                cleaned_df=st.session_state.get("cleaned_df"),
            )
        st.session_state["quality_report"] = report
        st.success("Quality report generated!")

    if "quality_report" in st.session_state:
        report = st.session_state["quality_report"]
        with st.expander("Preview Full Quality Report", expanded=True):
            st.code(report, language="text")

        st.download_button(
            label="⬇️ Download Quality Report (.txt)",
            data=report.encode("utf-8"),
            file_name=f"{Path(source_filename).stem}_data_quality_report.txt",
            mime="text/plain",
            width="stretch",
        )

    st.markdown("---")
    if "cleaned_df" in st.session_state:
        cleaned_df = st.session_state["cleaned_df"]
        cleaning_log = st.session_state.get("cleaning_log", [])
        stem = Path(source_filename).stem

        dl_csv, dl_xlsx = st.columns(2)
        with dl_csv:
            st.download_button(
                label="⬇️ Download Cleaned CSV",
                data=cleaned_df.to_csv(index=False).encode("utf-8"),
                file_name=f"{stem}_cleaned.csv",
                mime="text/csv",
                width="stretch",
            )
        with dl_xlsx:
            excel_buffer = io.BytesIO()
            with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
                cleaned_df.to_excel(writer, index=False, sheet_name="CleanedData")
                if cleaning_log:
                    pd.DataFrame(cleaning_log).to_excel(
                        writer, index=False, sheet_name="CleaningLog"
                    )
            st.download_button(
                label="⬇️ Download Cleaned Excel (.xlsx)",
                data=excel_buffer.getvalue(),
                file_name=f"{stem}_cleaned.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                width="stretch",
            )
    else:
        st.info("Run **Clean Dataset Now** in the Clean & Compare tab to unlock CSV and Excel exports.")

st.markdown("---")
st.caption("DataFlow 3D Studio · Python • Pandas • Plotly 3D • Streamlit • SQLite")
