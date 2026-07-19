import streamlit as st
from rips.db.database import load_all_data
from rips.pages.doctors import render_doctors
from rips.pages.historical import render_historical
from rips.pages.overview import render_overview
from rips.pages.rooms import render_rooms
from rips.pages.sandbox import render_sandbox
from rips.pages.scheduleur import render_scheduleur
from rips.ui.theme import apply_theme


def initialize_cache() -> None:
    """Load and cache all database data on first app run."""
    if "db_data" not in st.session_state:
        st.session_state.db_data = load_all_data()


def main() -> None:
    apply_theme()
    st.set_page_config(page_title="RIPS", page_icon="🏥", layout="wide")

    # Initialize database cache on app startup
    initialize_cache()

    st.sidebar.title("RIPS")
    st.sidebar.caption("Hospital operations")
    page = st.sidebar.radio(
        "Navigation",
        ["Overview", "Schuduleur", "Historcal", "Doctors", "Sandbox", "Rooms"],
        index=0,
    )

    pages = {
        "Overview": render_overview,
        "Schuduleur": render_scheduleur,
        "Historcal": render_historical,
        "Doctors": render_doctors,
        "Sandbox": render_sandbox,
        "Rooms": render_rooms,
    }

    pages[page]()


if __name__ == "__main__":
    main()
