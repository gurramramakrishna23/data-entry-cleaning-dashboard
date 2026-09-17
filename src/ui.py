import streamlit as st


def apply_premium_theme():
    """
    Global premium UI design system.
    """

    st.markdown(
        """
        <style>

        /* =====================================================
           GLOBAL APP
        ===================================================== */

        .stApp {
            background:
                radial-gradient(
                    circle at 10% 0%,
                    rgba(124, 58, 237, 0.10),
                    transparent 25%
                ),
                radial-gradient(
                    circle at 90% 10%,
                    rgba(37, 99, 235, 0.08),
                    transparent 25%
                ),
                #080A0F;
        }

        .main {
            background: transparent;
        }

        .block-container {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 5rem;
        }


        /* =====================================================
           TYPOGRAPHY
        ===================================================== */

        html,
        body,
        [class*="css"] {
            font-family:
                Inter,
                -apple-system,
                BlinkMacSystemFont,
                "Segoe UI",
                sans-serif;
        }

        h1 {
            font-size: 2.8rem !important;
            font-weight: 800 !important;
            letter-spacing: -0.055em !important;
            line-height: 1.05 !important;
        }

        h2 {
            font-size: 1.65rem !important;
            font-weight: 750 !important;
            letter-spacing: -0.035em !important;
        }

        h3 {
            font-size: 1.15rem !important;
            font-weight: 700 !important;
            letter-spacing: -0.015em !important;
        }

        p {
            color: #A7AFBF;
        }


        /* =====================================================
           SIDEBAR
        ===================================================== */

        section[data-testid="stSidebar"] {
            background:
                linear-gradient(
                    180deg,
                    #0B0D13 0%,
                    #080A0F 100%
                );

            border-right:
                1px solid rgba(255, 255, 255, 0.065);
        }

        section[data-testid="stSidebar"] > div {
            padding-top: 1rem;
        }

        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            color: #A7AFBF;
        }

        [data-testid="stSidebarNav"] {
            padding-top: 0.25rem;
        }

        [data-testid="stSidebarNav"] a {
            border-radius: 10px;
            margin: 4px 8px;
            transition: all 0.2s ease;
        }

        [data-testid="stSidebarNav"] a:hover {
            background:
                rgba(124, 58, 237, 0.10);
            transform: translateX(2px);
        }


        /* =====================================================
           BRAND
        ===================================================== */

        .premium-brand {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 20px;
        }

        .premium-brand-icon {
            width: 38px;
            height: 38px;
            display: flex;
            align-items: center;
            justify-content: center;

            border-radius: 11px;

            background:
                linear-gradient(
                    135deg,
                    #8B5CF6,
                    #6366F1
                );

            box-shadow:
                0 8px 25px
                rgba(124, 58, 237, 0.30);

            font-size: 20px;
        }

        .premium-brand-title {
            color: #F8FAFC;
            font-size: 15px;
            font-weight: 750;
            letter-spacing: -0.02em;
        }

        .premium-brand-subtitle {
            color: #667085;
            font-size: 11px;
            margin-top: 1px;
        }


        /* =====================================================
           HERO
        ===================================================== */

        .hero {
            position: relative;
            overflow: hidden;

            padding: 34px 36px;

            border-radius: 22px;

            border:
                1px solid rgba(255,255,255,0.075);

            background:
                linear-gradient(
                    135deg,
                    rgba(124,58,237,0.13),
                    rgba(37,99,235,0.06) 50%,
                    rgba(255,255,255,0.025)
                );

            box-shadow:
                0 25px 70px
                rgba(0,0,0,0.25);

            margin-bottom: 28px;
        }

        .hero::after {
            content: "";

            position: absolute;

            width: 280px;
            height: 280px;

            right: -100px;
            top: -120px;

            border-radius: 50%;

            background:
                radial-gradient(
                    circle,
                    rgba(139,92,246,0.18),
                    transparent 70%
                );

            pointer-events: none;
        }

        .hero-eyebrow {
            color: #A78BFA;
            font-size: 12px;
            font-weight: 750;
            text-transform: uppercase;
            letter-spacing: 0.12em;
            margin-bottom: 12px;
        }

        .hero-title {
            color: #F8FAFC;
            font-size: 38px;
            line-height: 1.05;
            font-weight: 800;
            letter-spacing: -0.055em;
            max-width: 800px;
        }

        .hero-title span {
            background:
                linear-gradient(
                    90deg,
                    #A78BFA,
                    #60A5FA
                );

            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-description {
            color: #98A2B3;
            font-size: 15px;
            line-height: 1.65;
            max-width: 720px;
            margin-top: 14px;
        }


        /* =====================================================
           SECTION HEADERS
        ===================================================== */

        .section-header {
            display: flex;
            align-items: center;
            justify-content: space-between;

            margin-top: 28px;
            margin-bottom: 14px;
        }

        .section-title {
            color: #F2F4F7;
            font-size: 18px;
            font-weight: 750;
            letter-spacing: -0.025em;
        }

        .section-subtitle {
            color: #667085;
            font-size: 12px;
            margin-top: 3px;
        }


        /* =====================================================
           KPI CARDS
        ===================================================== */

        .kpi-card {
            position: relative;
            overflow: hidden;

            min-height: 125px;

            padding: 19px;

            border-radius: 16px;

            background:
                linear-gradient(
                    145deg,
                    rgba(255,255,255,0.045),
                    rgba(255,255,255,0.018)
                );

            border:
                1px solid rgba(255,255,255,0.07);

            box-shadow:
                0 15px 45px
                rgba(0,0,0,0.16);

            transition:
                transform 0.2s ease,
                border-color 0.2s ease;
        }

        .kpi-card:hover {
            transform: translateY(-3px);

            border-color:
                rgba(139,92,246,0.28);
        }

        .kpi-label {
            color: #7E899C;
            font-size: 11px;
            font-weight: 650;
            text-transform: uppercase;
            letter-spacing: 0.07em;
        }

        .kpi-value {
            color: #F8FAFC;
            font-size: 30px;
            font-weight: 800;
            letter-spacing: -0.04em;
            margin-top: 8px;
        }

        .kpi-description {
            color: #667085;
            font-size: 11px;
            margin-top: 4px;
        }

        .kpi-icon {
            position: absolute;
            right: 15px;
            top: 15px;

            width: 34px;
            height: 34px;

            border-radius: 10px;

            display: flex;
            align-items: center;
            justify-content: center;

            background:
                rgba(139,92,246,0.10);

            font-size: 16px;
        }


        /* =====================================================
           GLASS CARDS
        ===================================================== */

        .glass-card {
            padding: 22px;

            border-radius: 17px;

            background:
                rgba(255,255,255,0.025);

            border:
                1px solid rgba(255,255,255,0.065);

            box-shadow:
                0 15px 45px
                rgba(0,0,0,0.13);
        }


        /* =====================================================
           STATUS BADGES
        ===================================================== */

        .status-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;

            padding: 5px 9px;

            border-radius: 999px;

            font-size: 11px;
            font-weight: 700;

            background:
                rgba(34,197,94,0.09);

            color: #86EFAC;

            border:
                1px solid rgba(34,197,94,0.15);
        }

        .status-dot {
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: #4ADE80;
        }


        /* =====================================================
           STREAMLIT METRICS
        ===================================================== */

        [data-testid="stMetric"] {
            background:
                linear-gradient(
                    145deg,
                    rgba(255,255,255,0.045),
                    rgba(255,255,255,0.018)
                );

            border:
                1px solid rgba(255,255,255,0.07);

            border-radius: 16px;

            padding: 16px;

            min-height: 105px;

            box-shadow:
                0 12px 35px
                rgba(0,0,0,0.14);
        }

        [data-testid="stMetricLabel"] {
            color: #818B9C !important;
            font-size: 0.75rem !important;
        }

        [data-testid="stMetricValue"] {
            color: #F8FAFC !important;
            font-weight: 750 !important;
        }


        /* =====================================================
           BUTTONS
        ===================================================== */

        .stButton > button {
            min-height: 44px;

            border-radius: 11px;

            border:
                1px solid rgba(255,255,255,0.09);

            background:
                linear-gradient(
                    135deg,
                    #8B5CF6,
                    #6366F1
                );

            color: white;

            font-weight: 700;

            box-shadow:
                0 8px 28px
                rgba(99,102,241,0.20);

            transition:
                transform 0.2s ease,
                box-shadow 0.2s ease;
        }

        .stButton > button:hover {
            transform: translateY(-2px);

            box-shadow:
                0 13px 35px
                rgba(99,102,241,0.30);
        }


        /* =====================================================
           DOWNLOAD BUTTON
        ===================================================== */

        .stDownloadButton > button {
            min-height: 44px;

            border-radius: 11px;

            border:
                1px solid rgba(255,255,255,0.09);

            background:
                rgba(255,255,255,0.035);

            color: #E5E7EB;

            font-weight: 650;
        }

        .stDownloadButton > button:hover {
            background:
                rgba(139,92,246,0.10);
        }


        /* =====================================================
           DATAFRAME
        ===================================================== */

        [data-testid="stDataFrame"] {
            border-radius: 14px;
            overflow: hidden;

            border:
                1px solid rgba(255,255,255,0.065);

            box-shadow:
                0 12px 35px
                rgba(0,0,0,0.12);
        }


        /* =====================================================
           INPUTS
        ===================================================== */

        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input {
            border-radius: 10px !important;

            background:
                rgba(255,255,255,0.035) !important;

            border:
                1px solid rgba(255,255,255,0.08) !important;
        }

        .stTextInput input:focus,
        .stTextArea textarea:focus,
        .stNumberInput input:focus {
            border-color:
                rgba(139,92,246,0.55) !important;

            box-shadow:
                0 0 0 2px
                rgba(139,92,246,0.10) !important;
        }


        /* =====================================================
           SELECT BOX
        ===================================================== */

        div[data-baseweb="select"] > div {
            border-radius: 10px !important;

            background:
                rgba(255,255,255,0.035) !important;

            border-color:
                rgba(255,255,255,0.08) !important;
        }


        /* =====================================================
           FILE UPLOADER
        ===================================================== */

        [data-testid="stFileUploader"] {
            border:
                1px dashed rgba(139,92,246,0.32);

            border-radius: 14px;

            background:
                rgba(139,92,246,0.025);

            padding: 6px;
        }


        /* =====================================================
           EXPANDERS
        ===================================================== */

        [data-testid="stExpander"] {
            border-radius: 14px !important;

            border:
                1px solid rgba(255,255,255,0.065) !important;

            background:
                rgba(255,255,255,0.018) !important;
        }


        /* =====================================================
           ALERTS
        ===================================================== */

        div[data-testid="stAlert"] {
            border-radius: 13px !important;

            border:
                1px solid rgba(255,255,255,0.07) !important;
        }


        /* =====================================================
           TABS
        ===================================================== */

        button[data-baseweb="tab"] {
            font-weight: 650;
        }


        /* =====================================================
           CODE
        ===================================================== */

        pre {
            border-radius: 12px !important;

            border:
                1px solid rgba(255,255,255,0.065) !important;

            background:
                #0D1017 !important;
        }


        /* =====================================================
           DIVIDERS
        ===================================================== */

        hr {
            border-color:
                rgba(255,255,255,0.065) !important;
        }


        /* =====================================================
           SCROLLBAR
        ===================================================== */

        ::-webkit-scrollbar {
            width: 7px;
            height: 7px;
        }

        ::-webkit-scrollbar-track {
            background: #080A0F;
        }

        ::-webkit-scrollbar-thumb {
            background: #272D3A;
            border-radius: 999px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: #394153;
        }


        /* =====================================================
           MOBILE
        ===================================================== */

        @media (max-width: 900px) {

            .block-container {
                padding-top: 1.25rem;
            }

            .hero {
                padding: 25px 22px;
            }

            .hero-title {
                font-size: 29px;
            }

            h1 {
                font-size: 2rem !important;
            }

        }

        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand():
    """
    Render sidebar brand.
    """

    st.sidebar.markdown(
        """
        <div class="premium-brand">

            <div class="premium-brand-icon">
                ✦
            </div>

            <div>
                <div class="premium-brand-title">
                    DataFlow
                </div>

                <div class="premium-brand-subtitle">
                    Data Quality Platform
                </div>
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(
    eyebrow,
    title,
    highlighted_title="",
    description="",
):
    """
    Render premium hero section.
    """

    title_html = title

    if highlighted_title:

        title_html = (
            f"{title} "
            f"<span>{highlighted_title}</span>"
        )

    st.markdown(
        f"""
        <div class="hero">

            <div class="hero-eyebrow">
                {eyebrow}
            </div>

            <div class="hero-title">
                {title_html}
            </div>

            <div class="hero-description">
                {description}
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(
    title,
    subtitle="",
):
    """
    Render a section header.
    """

    subtitle_html = ""

    if subtitle:

        subtitle_html = (
            f'<div class="section-subtitle">'
            f'{subtitle}'
            f'</div>'
        )

    st.markdown(
        f"""
        <div class="section-header">

            <div>

                <div class="section-title">
                    {title}
                </div>

                {subtitle_html}

            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label,
    value,
    description="",
    icon="✦",
):
    """
    Render a premium KPI card.
    """

    st.markdown(
        f"""
        <div class="kpi-card">

            <div class="kpi-icon">
                {icon}
            </div>

            <div class="kpi-label">
                {label}
            </div>

            <div class="kpi-value">
                {value}
            </div>

            <div class="kpi-description">
                {description}
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


def render_status_badge(
    text,
):
    """
    Render a status badge.
    """

    st.markdown(
        f"""
        <div class="status-badge">

            <span class="status-dot"></span>

            {text}

        </div>
        """,
        unsafe_allow_html=True,
    )