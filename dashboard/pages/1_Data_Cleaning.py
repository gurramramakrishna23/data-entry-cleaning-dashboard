import importlib
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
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
from src.data_quality_report import calculate_quality_score, get_quality_label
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
    page_title="Data Cleaning Studio — DataFlow 3D",
    page_icon="🧹",
    layout="wide",
)

apply_premium_theme()
render_brand("Cleaning & 3D Inspection")

render_hero(
    eyebrow="DEEP CLEANING STUDIO",
    title="Automated Cleaning",
    highlighted_title="& 3D Diagnostics.",
    description=(
        "Profile column health in 3D, audit quality issues and near-duplicates, "
        "execute deterministic repairs, and inspect before-vs-after impact."
    ),
)

if "original_df" not in st.session_state:
    st.warning("No dataset is currently loaded.")
    st.info(
        "Open the **Home** page and choose the Demo Employee Dataset or upload your own CSV/XLSX file."
    )
    st.stop()

original_df = st.session_state["original_df"]
dataset_name = st.session_state.get("dataset_name", "Current Dataset")

original_rows = len(original_df)
original_cols = len(original_df.columns)
original_missing = int(original_df.isnull().sum().sum())
original_dups = int(original_df.duplicated().sum())
quality_score = calculate_quality_score(original_df)
quality_label = get_quality_label(quality_score)

render_status_badge(
    f"Workspace Dataset: {dataset_name} · {original_rows:,} rows × {original_cols:,} columns"
)

render_kpi_row(
    [
        {"label": "Rows", "value": f"{original_rows:,}", "description": "Input records", "icon": "▤"},
        {"label": "Columns", "value": f"{original_cols:,}", "description": "Detected fields", "icon": "▥"},
        {"label": "Missing", "value": f"{original_missing:,}", "description": "Null cells", "icon": "⚠"},
        {"label": "Duplicates", "value": f"{original_dups:,}", "description": "Exact copies", "icon": "⧉"},
        {"label": "Quality Score", "value": f"{quality_score}/100", "description": quality_label, "icon": "✦"},
    ]
)

st.markdown("<div style='height: 14px;'></div>", unsafe_allow_html=True)

tab_inspect, tab_clean, tab_explore = st.tabs(
    [
        "🔍 3D Diagnostics & Audit",
        "🧹 Clean & Compare",
        "🧊 3D Explorer & Visuals",
    ]
)

with tab_inspect:
    render_section_header(
        "3D Column Health Landscape",
        "Inspect per-column completeness and uniqueness in interactive 3D space",
    )
    health_fig = create_3d_column_health_chart(original_df)
    if health_fig is not None:
        st.plotly_chart(health_fig, width="stretch")

    issues = detect_data_quality_issues(original_df)
    if issues:
        render_section_header("Detected Data Quality Issues", "Issue counts and breakdown")
        c1, c2 = st.columns([1, 1.25])
        with c1:
            fig = create_issue_bar_chart(issues)
            if fig is not None:
                st.plotly_chart(fig, width="stretch")
        with c2:
            st.dataframe(pd.DataFrame(issues), width="stretch", hide_index=True)
    else:
        st.success("No common data-quality issues were detected.")

    with st.expander("View Raw Dataset & Column Profile", expanded=False):
        t_raw, t_prof = st.tabs(["Raw Rows", "Column Profile"])
        with t_raw:
            st.dataframe(make_display_safe(original_df), width="stretch", hide_index=True)
        with t_prof:
            st.dataframe(
                make_display_safe(get_column_profile(original_df)),
                width="stretch",
                hide_index=True,
            )

    potential_duplicates = detect_duplicate_groups(original_df)
    render_section_header("Potential Duplicate Records", "Flagged for human review only")
    if potential_duplicates.empty:
        st.success("No potential duplicate records detected.")
    else:
        st.warning(f"{len(potential_duplicates):,} record(s) may be duplicates.")
        st.dataframe(make_display_safe(potential_duplicates), width="stretch", hide_index=True)

with tab_clean:
    render_section_header(
        "Execute Cleaning Engine",
        "Standardize columns, normalize formats, remove exact duplicates, and fill gaps",
    )

    if st.button("🚀 Clean Dataset", type="primary", width="stretch", key="sub_clean_btn"):
        with st.spinner("Cleaning dataset..."):
            cleaned_df, cleaning_log = clean_dataset(original_df)
        st.session_state["cleaned_df"] = cleaned_df
        st.session_state["cleaning_log"] = cleaning_log
        st.success("Dataset cleaning completed!")

    if "cleaned_df" not in st.session_state:
        st.info("Click **Clean Dataset** above to compare before vs after quality.")
    else:
        cleaned_df = st.session_state["cleaned_df"]
        cleaning_log = st.session_state.get("cleaning_log", [])

        cleaned_score = calculate_quality_score(cleaned_df)
        cleaned_label = get_quality_label(cleaned_score)

        after_missing = int(cleaned_df.isnull().sum().sum())
        after_dups = int(cleaned_df.duplicated().sum())

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Quality Score", f"{cleaned_score}/100", delta=cleaned_score - quality_score)
        m2.metric("Rows After", f"{len(cleaned_df):,}", delta=len(cleaned_df) - original_rows)
        m3.metric("Missing After", f"{after_missing:,}", delta=after_missing - original_missing)
        m4.metric("Duplicates After", f"{after_dups:,}", delta=after_dups - original_dups)
        st.caption(f"Cleaned status: **{cleaned_label}**")

        st.plotly_chart(
            create_3d_before_after_chart(original_df, cleaned_df),
            width="stretch",
        )

        sub_data, sub_profile, sub_log = st.tabs(
            ["✨ Cleaned Dataset", "🔍 Cleaned Profile", "📋 Cleaning Log"]
        )
        with sub_data:
            st.dataframe(make_display_safe(cleaned_df), width="stretch", hide_index=True)
        with sub_profile:
            st.dataframe(
                make_display_safe(get_column_profile(cleaned_df)),
                width="stretch",
                hide_index=True,
            )
        with sub_log:
            if cleaning_log:
                st.dataframe(pd.DataFrame(cleaning_log), width="stretch", hide_index=True)
            else:
                st.success("No cleaning operations were required.")

with tab_explore:
    active_df = st.session_state.get("cleaned_df", original_df)
    render_section_header(
        "Interactive 3D Data Explorer",
        "Using cleaned dataset if available, otherwise original dataset",
    )
    render_3d_data_explorer(active_df, key_prefix="clean_page")
    st.markdown("---")
    render_numeric_and_categorical_charts(active_df, key_prefix="clean_page")

st.markdown("---")
st.caption("DataFlow 3D Cleaning Studio · Python • Pandas • Plotly 3D • Streamlit")
