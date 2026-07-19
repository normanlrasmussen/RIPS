import streamlit as st


def apply_theme() -> None:
    theme_base = str(st.get_option("theme.base")).lower()
    is_dark = theme_base == "dark"

    background_color = "#111827" if is_dark else "#ffffff"
    sidebar_color = "#f8fafc" if is_dark else "#f8fafc"
    text_color = "#f9fafb" if is_dark else "#111827"
    accent = "#2e8b57"
    accent_soft = "#3cb371"

    st.markdown(
        f"""
        <style>
        :root {{
            --primary-color: {accent};
            --secondary-color: {accent_soft};
            --background-color: {background_color};
            --sidebar-color: {sidebar_color};
            --text-color: {text_color};
        }}

        .stApp {{
            background-color: var(--background-color);
            color: var(--text-color);
        }}

        .stSidebar {{
            background-color: var(--sidebar-color);
            color: var(--text-color);
        }}

        .stButton>button, .stDownloadButton>button {{
            background-color: var(--primary-color);
            color: white;
            border: 1px solid var(--secondary-color);
        }}

        .stRadio > div[role="radiogroup"] > label, .stSelectbox > div > div {{
            color: var(--text-color);
        }}

        .stRadio > div > label, .stSelectbox > div > label {{
            color: var(--text-color);
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
