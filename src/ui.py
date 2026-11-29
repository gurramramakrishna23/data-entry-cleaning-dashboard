import html
import pandas as pd
import streamlit as st


def make_display_safe(df):
    """Prepare a DataFrame copy with uniform types for Streamlit display."""
    if df is None:
        return df

    display_df = df.copy()

    for column in display_df.columns:
        if display_df[column].dtype != "object":
            continue

        non_null = display_df[column].dropna()
        if non_null.empty:
            continue

        if non_null.map(type).nunique() > 1:
            display_df[column] = display_df[column].map(
                lambda v: v
                if pd.isna(v)
                else (v.isoformat() if isinstance(v, pd.Timestamp) else str(v))
            )

    return display_df


def apply_premium_theme():
    """Inject global 3D glassmorphism dark design system across all pages."""
    st.markdown(
        """
        <style>
        /* =====================================================
           GLOBAL CANVAS & ARCHITECTURAL GRID
        ===================================================== */
        .stApp {
            background-color: #07090F;
            background-image:
                radial-gradient(circle at 12% 4%, rgba(139, 92, 246, 0.16), transparent 34%),
                radial-gradient(circle at 88% 8%, rgba(56, 189, 248, 0.12), transparent 32%),
                radial-gradient(circle at 50% 90%, rgba(16, 185, 129, 0.06), transparent 40%),
                linear-gradient(to right, rgba(148, 163, 184, 0.03) 1px, transparent 1px),
                linear-gradient(to bottom, rgba(148, 163, 184, 0.03) 1px, transparent 1px);
            background-size: 100% 100%, 100% 100%, 100% 100%, 48px 48px, 48px 48px;
        }

        .main {
            background: transparent;
        }

        .block-container {
            max-width: 1460px;
            padding-top: 1.75rem;
            padding-bottom: 4rem;
        }

        html, body, [class*="css"] {
            font-family: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }

        p {
            color: #94A3B8;
        }

        /* =====================================================
           SIDEBAR
        ===================================================== */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0B0E17 0%, #07090F 100%);
            border-right: 1px solid rgba(148, 163, 184, 0.12);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1rem;
        }

        [data-testid="stSidebarNav"] a {
            border-radius: 10px;
            margin: 3px 8px;
            transition: transform 0.2s ease, background-color 0.2s ease;
        }

        [data-testid="stSidebarNav"] a:hover {
            background: rgba(139, 92, 246, 0.14);
            transform: translateX(3px);
        }

        /* =====================================================
           BRAND MARK
        ===================================================== */
        .premium-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 10px 12px;
            margin-bottom: 14px;
            border-radius: 14px;
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(148, 163, 184, 0.14);
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.25);
        }

        .premium-brand-icon {
            width: 38px;
            height: 38px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 11px;
            background: linear-gradient(135deg, #8B5CF6, #38BDF8);
            box-shadow: 0 8px 22px rgba(139, 92, 246, 0.35);
            font-size: 18px;
            color: #FFFFFF;
            font-weight: 800;
        }

        .premium-brand-title {
            color: #F8FAFC;
            font-size: 15px;
            font-weight: 800;
            letter-spacing: -0.02em;
        }

        .premium-brand-subtitle {
            color: #38BDF8;
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.04em;
        }

        /* =====================================================
           3D HERO BANNER WITH ANIMATED 3D CUBE
        ===================================================== */
        .hero-3d {
            position: relative;
            overflow: hidden;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 32px;
            padding: 32px 36px;
            margin-bottom: 24px;
            border-radius: 22px;
            border: 1px solid rgba(139, 92, 246, 0.24);
            background:
                linear-gradient(
                    135deg,
                    rgba(139, 92, 246, 0.14) 0%,
                    rgba(56, 189, 248, 0.08) 48%,
                    rgba(15, 23, 42, 0.85) 100%
                );
            box-shadow:
                0 28px 65px rgba(0, 0, 0, 0.42),
                inset 0 1px 0 rgba(255, 255, 255, 0.08);
            transform: perspective(1200px) translateZ(0);
        }

        .hero-3d-copy {
            position: relative;
            z-index: 2;
            max-width: 820px;
        }

        .hero-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 5px 12px;
            border-radius: 999px;
            background: rgba(139, 92, 246, 0.14);
            border: 1px solid rgba(139, 92, 246, 0.34);
            color: #C4B5FD;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.11em;
            margin-bottom: 14px;
        }

        .hero-title {
            color: #F8FAFC;
            font-size: 36px;
            line-height: 1.08;
            font-weight: 800;
            letter-spacing: -0.04em;
        }

        .hero-title span {
            background: linear-gradient(95deg, #A78BFA, #38BDF8, #34D399);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-description {
            color: #CBD5E1;
            font-size: 15px;
            line-height: 1.65;
            margin-top: 12px;
        }

        .hero-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 16px;
        }

        .hero-pill {
            padding: 5px 11px;
            border-radius: 999px;
            background: rgba(15, 23, 42, 0.65);
            border: 1px solid rgba(148, 163, 184, 0.18);
            color: #E2E8F0;
            font-size: 11.5px;
            font-weight: 600;
        }

        /* CSS 3D Rotating Isometric Cube */
        .cube-stage {
            position: relative;
            z-index: 2;
            width: 116px;
            height: 116px;
            flex-shrink: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            perspective: 520px;
        }

        .cube-3d {
            width: 68px;
            height: 68px;
            position: relative;
            transform-style: preserve-3d;
            animation: spinCube3d 14s linear infinite;
        }

        .cube-face {
            position: absolute;
            width: 68px;
            height: 68px;
            border-radius: 12px;
            border: 1.5px solid rgba(56, 189, 248, 0.55);
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.22), rgba(56, 189, 248, 0.10));
            box-shadow: inset 0 0 18px rgba(139, 92, 246, 0.25);
            backdrop-filter: blur(4px);
        }

        .face-front  { transform: translateZ(34px); }
        .face-back   { transform: rotateY(180deg) translateZ(34px); }
        .face-right  { transform: rotateY(90deg) translateZ(34px); }
        .face-left   { transform: rotateY(-90deg) translateZ(34px); }
        .face-top    { transform: rotateX(90deg) translateZ(34px); }
        .face-bottom { transform: rotateX(-90deg) translateZ(34px); }

        @keyframes spinCube3d {
            0%   { transform: rotateX(-22deg) rotateY(0deg); }
            100% { transform: rotateX(-22deg) rotateY(360deg); }
        }

        /* =====================================================
           SECTION HEADERS
        ===================================================== */
        .section-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 22px 0 12px;
        }

        .section-title {
            color: #F8FAFC;
            font-size: 19px;
            font-weight: 750;
            letter-spacing: -0.02em;
        }

        .section-subtitle {
            color: #94A3B8;
            font-size: 13px;
            margin-top: 3px;
        }

        /* =====================================================
           3D PERSPECTIVE KPI & WORKFLOW CARDS
        ===================================================== */
        .kpi-card {
            position: relative;
            overflow: hidden;
            min-height: 122px;
            padding: 18px;
            border-radius: 16px;
            background: linear-gradient(150deg, rgba(30, 41, 59, 0.62), rgba(15, 23, 42, 0.85));
            border: 1px solid rgba(148, 163, 184, 0.14);
            box-shadow:
                0 18px 38px rgba(0, 0, 0, 0.32),
                inset 0 1px 0 rgba(255, 255, 255, 0.06);
            transform: perspective(900px) rotateX(0deg) translateY(0px);
            transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
        }

        .kpi-card:hover {
            transform: perspective(900px) rotateX(4deg) translateY(-5px);
            border-color: rgba(139, 92, 246, 0.45);
            box-shadow:
                0 24px 48px rgba(139, 92, 246, 0.16),
                inset 0 1px 0 rgba(255, 255, 255, 0.12);
        }

        .kpi-label {
            color: #94A3B8;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }

        .kpi-value {
            color: #F8FAFC;
            font-size: 28px;
            font-weight: 800;
            letter-spacing: -0.04em;
            margin-top: 8px;
        }

        .kpi-description {
            color: #64748B;
            font-size: 11.5px;
            margin-top: 5px;
        }

        .kpi-icon {
            position: absolute;
            right: 14px;
            top: 14px;
            width: 34px;
            height: 34px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            background: rgba(139, 92, 246, 0.16);
            border: 1px solid rgba(139, 92, 246, 0.26);
            font-size: 15px;
        }

        .workflow-step-card {
            padding: 22px;
            min-height: 155px;
            border-radius: 16px;
            background: linear-gradient(155deg, rgba(30, 41, 59, 0.55), rgba(15, 23, 42, 0.85));
            border: 1px solid rgba(148, 163, 184, 0.14);
            box-shadow: 0 16px 36px rgba(0, 0, 0, 0.28);
            transition: transform 0.25s ease, border-color 0.25s ease;
        }

        .workflow-step-card:hover {
            transform: perspective(900px) rotateX(3deg) translateY(-4px);
            border-color: rgba(56, 189, 248, 0.42);
        }

        .workflow-step-num {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 999px;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.30);
            color: #7DD3FC;
            font-size: 11px;
            font-weight: 700;
            margin-bottom: 10px;
        }

        .workflow-step-title {
            color: #F8FAFC;
            font-size: 16px;
            font-weight: 750;
            margin-bottom: 6px;
        }

        .workflow-step-desc {
            color: #94A3B8;
            font-size: 13px;
            line-height: 1.55;
        }

        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 6px 12px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            background: rgba(16, 185, 129, 0.12);
            color: #A7F3D0;
            border: 1px solid rgba(16, 185, 129, 0.28);
            margin-bottom: 14px;
        }

        .status-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #34D399;
            box-shadow: 0 0 10px #34D399;
        }

        /* =====================================================
           STREAMLIT NATIVE WIDGET POLISH
        ===================================================== */
        [data-testid="stMetric"] {
            background: linear-gradient(150deg, rgba(30, 41, 59, 0.58), rgba(15, 23, 42, 0.85));
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 16px;
            padding: 16px;
            min-height: 105px;
            box-shadow: 0 14px 32px rgba(0, 0, 0, 0.25);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-3px);
            border-color: rgba(139, 92, 246, 0.35);
        }

        [data-testid="stMetricLabel"] {
            color: #94A3B8 !important;
            font-size: 0.78rem !important;
        }

        [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-weight: 750 !important;
        }

        [data-baseweb="tab-list"] {
            gap: 8px;
            padding: 6px;
            border-radius: 14px;
            background: rgba(15, 23, 42, 0.75);
            border: 1px solid rgba(148, 163, 184, 0.14);
            margin-bottom: 18px;
        }

        button[data-baseweb="tab"] {
            border-radius: 10px !important;
            padding: 8px 16px !important;
            font-weight: 600 !important;
            color: #94A3B8 !important;
        }

        button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.28), rgba(56, 189, 248, 0.20)) !important;
            color: #F8FAFC !important;
            border: 1px solid rgba(139, 92, 246, 0.42) !important;
        }

        .stButton > button {
            min-height: 44px;
            border-radius: 11px;
            border: 1px solid rgba(255, 255, 255, 0.12);
            background: linear-gradient(135deg, #8B5CF6, #3B82F6);
            color: white;
            font-weight: 700;
            box-shadow: 0 10px 26px rgba(99, 102, 241, 0.25);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }

        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 14px 34px rgba(139, 92, 246, 0.38);
        }

        .stDownloadButton > button {
            min-height: 44px;
            border-radius: 11px;
            border: 1px solid rgba(148, 163, 184, 0.22);
            background: rgba(15, 23, 42, 0.75);
            color: #E2E8F0;
            font-weight: 650;
        }

        .stDownloadButton > button:hover {
            border-color: rgba(56, 189, 248, 0.48);
            background: rgba(56, 189, 248, 0.12);
        }

        [data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.14);
            box-shadow: 0 14px 34px rgba(0, 0, 0, 0.24);
        }

        [data-testid="stFileUploader"] {
            border: 1px dashed rgba(139, 92, 246, 0.40);
            border-radius: 14px;
            background: rgba(139, 92, 246, 0.04);
            padding: 6px;
        }

        [data-testid="stExpander"] {
            border-radius: 14px !important;
            border: 1px solid rgba(148, 163, 184, 0.14) !important;
            background: rgba(15, 23, 42, 0.52) !important;
        }

        hr {
            border-color: rgba(148, 163, 184, 0.12) !important;
        }

        @media (max-width: 900px) {
            .hero-3d {
                flex-direction: column;
                align-items: flex-start;
                padding: 24px 20px;
            }
            .cube-stage {
                display: none;
            }
            .hero-title {
                font-size: 27px;
            }
        }

        @media (prefers-reduced-motion: reduce) {
            .cube-3d {
                animation: none !important;
            }
            .kpi-card, .workflow-step-card, [data-testid="stMetric"], .stButton > button {
                transition: none !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand(subtitle="3D Data Quality Studio"):
    """Render sidebar brand badge."""
    safe_sub = html.escape(subtitle)
    st.sidebar.markdown(
        f"""
        <div class="premium-brand">
            <div class="premium-brand-icon">3D</div>
            <div>
                <div class="premium-brand-title">DataFlow Studio</div>
                <div class="premium-brand-subtitle">{safe_sub}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(eyebrow, title, highlighted_title="", description="", pills=None):
    """Render 3D glass hero banner with an animated CSS 3D cube."""
    safe_eyebrow = html.escape(eyebrow)
    safe_title = html.escape(title)
    safe_desc = html.escape(description)

    title_html = safe_title
    if highlighted_title:
        title_html = f"{safe_title} <span>{html.escape(highlighted_title)}</span>"

    pills_html = ""
    if pills:
        pill_spans = "".join(
            f'<span class="hero-pill">{html.escape(p)}</span>' for p in pills
        )
        pills_html = f'<div class="hero-pills">{pill_spans}</div>'

    st.markdown(
        f"""
        <div class="hero-3d">
            <div class="hero-3d-copy">
                <div class="hero-eyebrow">{safe_eyebrow}</div>
                <div class="hero-title">{title_html}</div>
                <div class="hero-description">{safe_desc}</div>
                {pills_html}
            </div>
            <div class="cube-stage" aria-hidden="true">
                <div class="cube-3d">
                    <div class="cube-face face-front"></div>
                    <div class="cube-face face-back"></div>
                    <div class="cube-face face-right"></div>
                    <div class="cube-face face-left"></div>
                    <div class="cube-face face-top"></div>
                    <div class="cube-face face-bottom"></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title, subtitle=""):
    """Render consistent section title and muted subtitle."""
    safe_title = html.escape(title)
    subtitle_html = (
        f'<div class="section-subtitle">{html.escape(subtitle)}</div>'
        if subtitle
        else ""
    )
    st.markdown(
        f"""
        <div class="section-header">
            <div>
                <div class="section-title">{safe_title}</div>
                {subtitle_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label, value, description="", icon="✦"):
    """Render a single 3D perspective KPI card."""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-icon">{html.escape(str(icon))}</div>
            <div class="kpi-label">{html.escape(str(label))}</div>
            <div class="kpi-value">{html.escape(str(value))}</div>
            <div class="kpi-description">{html.escape(str(description))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(items):
    """Render a responsive row of 3D KPI cards from a list of dicts."""
    if not items:
        return
    cols = st.columns(len(items))
    for col, item in zip(cols, items):
        with col:
            render_kpi_card(
                label=item["label"],
                value=item["value"],
                description=item.get("description", ""),
                icon=item.get("icon", "✦"),
            )


def render_workflow_cards(steps):
    """Render onboarding workflow step cards in a 4-column grid."""
    cols = st.columns(len(steps))
    for col, step in zip(cols, steps):
        with col:
            st.markdown(
                f"""
                <div class="workflow-step-card">
                    <div class="workflow-step-num">{html.escape(step['step'])}</div>
                    <div class="workflow-step-title">{html.escape(step['title'])}</div>
                    <div class="workflow-step-desc">{html.escape(step['desc'])}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_status_badge(text):
    """Render active dataset status badge."""
    st.markdown(
        f"""
        <div class="status-badge">
            <span class="status-dot"></span>
            <span>{html.escape(text)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
