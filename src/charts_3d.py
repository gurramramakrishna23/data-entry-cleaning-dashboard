import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DARK_PALETTE = [
    "#8B5CF6",
    "#38BDF8",
    "#34D399",
    "#FBBF24",
    "#F472B6",
]


def style_plotly_fig(fig, title=None, height=430, is_3d=False):
    """Apply consistent dark glass styling to 2D and 3D Plotly figures."""
    layout_kwargs = {
        "template": "plotly_dark",
        "paper_bgcolor": "rgba(15, 23, 42, 0.55)",
        "plot_bgcolor": "rgba(7, 9, 15, 0.45)",
        "font": {"color": "#E2E8F0", "family": "Inter, sans-serif"},
        "height": height,
        "margin": {"l": 20, "r": 20, "t": 54 if title else 24, "b": 20},
    }
    if title:
        layout_kwargs["title"] = {
            "text": title,
            "font": {"size": 16, "color": "#F8FAFC"},
            "x": 0.02,
        }

    if is_3d:
        axis_style = {
            "backgroundcolor": "rgba(15, 23, 42, 0.65)",
            "gridcolor": "rgba(148, 163, 184, 0.18)",
            "zerolinecolor": "rgba(148, 163, 184, 0.25)",
            "showbackground": True,
            "nticks": 5,
            "tickfont": {"size": 10},
        }
        layout_kwargs["scene"] = {
            "xaxis": axis_style,
            "yaxis": axis_style,
            "zaxis": axis_style,
            "camera": {"eye": {"x": 1.55, "y": 1.45, "z": 1.15}},
        }
    else:
        layout_kwargs["xaxis"] = {"gridcolor": "rgba(148, 163, 184, 0.12)"}
        layout_kwargs["yaxis"] = {"gridcolor": "rgba(148, 163, 184, 0.12)"}

    fig.update_layout(**layout_kwargs)
    return fig


def build_issue_chart_df(issues):
    """Aggregate detected quality issue counts into a plotting DataFrame."""
    issue_types = [
        "Missing Values",
        "Duplicate Rows",
        "Potential Duplicates",
        "Invalid Email",
        "Extra Whitespace",
    ]
    rows = [
        {
            "Issue Type": issue_type,
            "Count": sum(issue["issue"] == issue_type for issue in issues),
        }
        for issue_type in issue_types
    ]
    chart_df = pd.DataFrame(rows)
    return chart_df[chart_df["Count"] > 0]


def create_issue_bar_chart(issues):
    """Build a dark-themed issue breakdown bar chart."""
    chart_df = build_issue_chart_df(issues)
    if chart_df.empty:
        return None
    fig = px.bar(
        chart_df,
        x="Issue Type",
        y="Count",
        color="Issue Type",
        color_discrete_sequence=DARK_PALETTE,
    )
    fig.update_layout(showlegend=False)
    return style_plotly_fig(fig, title="Detected Quality Issues Breakdown", height=380)


def create_3d_column_health_chart(df):
    """Plot each dataset column in interactive 3D space (Column x Completeness x Uniqueness)."""
    if df is None or df.empty:
        return None

    total_rows = max(len(df), 1)
    records = []
    for idx, col in enumerate(df.columns):
        series = df[col]
        missing = int(series.isnull().sum())
        completeness = round(((total_rows - missing) / total_rows) * 100, 1)
        unique_count = int(series.nunique(dropna=True))
        uniqueness = round((unique_count / total_rows) * 100, 1)
        records.append(
            {
                "idx": idx,
                "column": str(col),
                "completeness": completeness,
                "uniqueness": uniqueness,
                "missing": missing,
            }
        )

    health_df = pd.DataFrame(records)
    fig = go.Figure()

    # Vertical 3D stems from floor (z=0) to each column sphere
    stem_x, stem_y, stem_z = [], [], []
    for row in records:
        stem_x.extend([row["idx"], row["idx"], None])
        stem_y.extend([row["completeness"], row["completeness"], None])
        stem_z.extend([0, row["uniqueness"], None])

    fig.add_trace(
        go.Scatter3d(
            x=stem_x,
            y=stem_y,
            z=stem_z,
            mode="lines",
            line={"color": "rgba(148, 163, 184, 0.35)", "width": 3},
            hoverinfo="skip",
            showlegend=False,
        )
    )

    fig.add_trace(
        go.Scatter3d(
            x=health_df["idx"],
            y=health_df["completeness"],
            z=health_df["uniqueness"],
            mode="markers+text",
            text=health_df["column"],
            textposition="top center",
            textfont={"size": 10, "color": "#CBD5E1"},
            marker={
                "size": [10 + min(m, 20) * 0.6 for m in health_df["missing"]],
                "color": health_df["completeness"],
                "colorscale": [[0, "#F43F5E"], [0.5, "#FBBF24"], [1, "#34D399"]],
                "cmin": 0,
                "cmax": 100,
                "line": {"width": 1.5, "color": "#F8FAFC"},
                "colorbar": {"title": "Completeness %", "thickness": 12},
            },
            customdata=health_df[["column", "missing"]].values,
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Completeness: %{y}%<br>"
                "Uniqueness: %{z}%<br>"
                "Missing values: %{customdata[1]}<extra></extra>"
            ),
            showlegend=False,
        )
    )

    style_plotly_fig(
        fig,
        title="3D Column Health Landscape (Drag to Rotate)",
        height=490,
        is_3d=True,
    )
    fig.update_layout(
        scene={
            "xaxis": {
                "title": "Column",
                "tickvals": health_df["idx"].tolist(),
                "ticktext": health_df["column"].tolist(),
            },
            "yaxis": {"title": "Completeness %", "range": [0, 105]},
            "zaxis": {"title": "Uniqueness %", "range": [0, 105]},
        }
    )
    return fig


def create_3d_before_after_chart(original_df, cleaned_df):
    """Compare column completeness before vs after cleaning in 3D space."""
    common_cols = [c for c in original_df.columns if c in cleaned_df.columns]
    if not common_cols:
        common_cols = list(cleaned_df.columns)

    rows = []
    for stage_idx, (stage_name, frame, color) in enumerate(
        [
            ("Before Cleaning", original_df, "#F472B6"),
            ("After Cleaning", cleaned_df, "#34D399"),
        ]
    ):
        total = max(len(frame), 1)
        for col_idx, col in enumerate(common_cols):
            if col not in frame.columns:
                continue
            missing = int(frame[col].isnull().sum())
            completeness = round(((total - missing) / total) * 100, 1)
            rows.append(
                {
                    "stage_idx": stage_idx,
                    "stage": stage_name,
                    "col_idx": col_idx,
                    "column": str(col),
                    "completeness": completeness,
                    "missing": missing,
                    "color": color,
                }
            )

    comp_df = pd.DataFrame(rows)
    fig = go.Figure()

    for stage_name, group in comp_df.groupby("stage"):
        fig.add_trace(
            go.Scatter3d(
                x=group["col_idx"],
                y=group["stage_idx"],
                z=group["completeness"],
                mode="markers+lines",
                name=stage_name,
                marker={
                    "size": 8,
                    "color": group["color"].iloc[0],
                    "line": {"width": 1, "color": "#F8FAFC"},
                },
                line={"width": 4, "color": group["color"].iloc[0]},
                customdata=group[["column", "missing"]].values,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    f"{stage_name}<br>"
                    "Completeness: %{z}%<br>"
                    "Missing cells: %{customdata[1]}<extra></extra>"
                ),
            )
        )

    style_plotly_fig(
        fig,
        title="3D Cleaning Impact: Before vs After Completeness",
        height=470,
        is_3d=True,
    )
    fig.update_layout(
        scene={
            "xaxis": {
                "title": "Column",
                "tickvals": list(range(len(common_cols))),
                "ticktext": [str(c) for c in common_cols],
            },
            "yaxis": {
                "title": "Stage",
                "tickvals": [0, 1],
                "ticktext": ["Before", "After"],
            },
            "zaxis": {"title": "Completeness %", "range": [0, 105]},
        }
    )
    return fig


def _is_identifier_like(col_name):
    name = str(col_name).lower().strip()
    return any(
        token in name
        for token in ("phone", "mobile", "contact", "zip", "postal")
    ) or name == "id" or name.endswith("_id")


def _pick_default_color_column(df, categorical_cols):
    """Prefer a low-cardinality categorical column (e.g. Department, City) for 3D legends."""
    best_col = None
    best_score = 10**9
    for col in categorical_cols:
        if _is_identifier_like(col) or "email" in str(col).lower() or "name" in str(col).lower():
            continue
        nunique = int(df[col].nunique(dropna=True))
        if 2 <= nunique <= 12 and nunique < best_score:
            best_score = nunique
            best_col = col
    return best_col or (categorical_cols[0] if categorical_cols else None)


def render_3d_data_explorer(df, key_prefix="main"):
    """Render an interactive 3D scatter explorer for dataset exploration."""
    if df is None or df.empty:
        st.info("Load a non-empty dataset to explore it in 3D.")
        return

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(
        include=["object", "string", "category", "bool"]
    ).columns.tolist()

    if not numeric_cols:
        st.info(
            "Add at least one numeric column to unlock the multi-axis 3D Data Explorer."
        )
        return

    plot_df = df.copy().reset_index(drop=True)
    plot_df["_row_index"] = plot_df.index + 1

    preferred_numeric = [c for c in numeric_cols if not _is_identifier_like(c)]
    ordered_defaults = preferred_numeric + ["_row_index"] + [
        c for c in numeric_cols if c not in preferred_numeric
    ]

    axis_candidates = numeric_cols + ["_row_index"]
    default_x = ordered_defaults[0]
    default_y = ordered_defaults[1] if len(ordered_defaults) > 1 else "_row_index"
    default_z = ordered_defaults[2] if len(ordered_defaults) > 2 else "_row_index"

    default_color_col = _pick_default_color_column(df, categorical_cols)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        x_col = st.selectbox(
            "3D X-Axis",
            axis_candidates,
            index=axis_candidates.index(default_x),
            key=f"{key_prefix}_3d_x",
        )
    with col2:
        y_col = st.selectbox(
            "3D Y-Axis",
            axis_candidates,
            index=axis_candidates.index(default_y),
            key=f"{key_prefix}_3d_y",
        )
    with col3:
        z_col = st.selectbox(
            "3D Z-Axis",
            axis_candidates,
            index=axis_candidates.index(default_z),
            key=f"{key_prefix}_3d_z",
        )
    with col4:
        color_options = ["None"] + categorical_cols + numeric_cols
        default_color_idx = (
            color_options.index(default_color_col)
            if default_color_col in color_options
            else 0
        )
        color_choice = st.selectbox(
            "Color By",
            color_options,
            index=default_color_idx,
            key=f"{key_prefix}_3d_color",
        )

    needed_cols = list(dict.fromkeys([x_col, y_col, z_col]))
    clean_plot_df = plot_df.dropna(subset=needed_cols).copy()
    if clean_plot_df.empty:
        st.warning("Selected 3D axes contain only missing values.")
        return

    color_arg = None if color_choice == "None" else color_choice
    if color_arg and color_arg in categorical_cols:
        clean_plot_df[color_arg] = clean_plot_df[color_arg].fillna("Missing").astype(str)

    fig = px.scatter_3d(
        clean_plot_df.head(1500),
        x=x_col,
        y=y_col,
        z=z_col,
        color=color_arg,
        color_discrete_sequence=DARK_PALETTE,
        opacity=0.90,
    )
    fig.update_traces(marker={"size": 7, "line": {"width": 0.8, "color": "#0F172A"}})
    style_plotly_fig(
        fig,
        title=f"Interactive 3D Scatter Explorer ({x_col} × {y_col} × {z_col})",
        height=520,
        is_3d=True,
    )
    st.plotly_chart(fig, width="stretch")


def render_numeric_and_categorical_charts(df, key_prefix="main"):
    """Render dark-themed numeric histogram and categorical bar chart."""
    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    categorical_columns = df.select_dtypes(
        include=["object", "string", "category"]
    ).columns.tolist()

    left_col, right_col = st.columns(2)

    with left_col:
        if numeric_columns:
            selected_numeric = st.selectbox(
                "Numeric column distribution",
                numeric_columns,
                key=f"{key_prefix}_num_col",
            )
            numeric_data = df[[selected_numeric]].dropna()
            if not numeric_data.empty:
                fig = px.histogram(
                    numeric_data,
                    x=selected_numeric,
                    color_discrete_sequence=["#8B5CF6"],
                )
                style_plotly_fig(
                    fig,
                    title=f"Distribution of {selected_numeric}",
                    height=380,
                )
                st.plotly_chart(fig, width="stretch")
        else:
            st.info("No numeric columns available for histogram plotting.")

    with right_col:
        if categorical_columns:
            selected_category = st.selectbox(
                "Categorical column breakdown",
                categorical_columns,
                key=f"{key_prefix}_cat_col",
            )
            counts = (
                df[selected_category]
                .astype(str)
                .value_counts()
                .head(15)
                .reset_index()
            )
            counts.columns = [selected_category, "Count"]
            if not counts.empty:
                fig = px.bar(
                    counts,
                    x=selected_category,
                    y="Count",
                    color=selected_category,
                    color_discrete_sequence=DARK_PALETTE,
                )
                fig.update_layout(showlegend=False)
                style_plotly_fig(
                    fig,
                    title=f"Top Values in {selected_category}",
                    height=380,
                )
                st.plotly_chart(fig, width="stretch")
        else:
            st.info("No categorical columns available for bar plotting.")
