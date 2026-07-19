import sqlite3
from pathlib import Path
from typing import Any, Dict, List


def get_db_path() -> Path:
    """Get the path to the hospital scheduler database."""
    # Navigate from rips/db/database.py to the root streamlit folder
    # Path structure: /home/.../streamlit/rips/db/database.py
    # We need to go up 3 levels to reach /home/.../streamlit
    return Path(__file__).parent.parent.parent / "hospital_scheduler.db"


def load_all_data() -> Dict[str, List[Dict[str, Any]]]:
    """
    Load all data from the hospital scheduler database.
    Returns a dictionary with table names as keys and lists of row dicts as values.
    """
    db_path = get_db_path()
    data = {}

    if not db_path.exists():
        return data

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Define all tables to load
    tables = [
        "emergencies",
        "doctors",
        "doctor_emergency_coverage",
        "rooms",
        "room_emergency_compatibility",
        "historical_cases",
    ]

    for table_name in tables:
        try:
            # Get column names for the table
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = [col[1] for col in cursor.fetchall()]

            if columns:
                # Build SELECT statement with explicit column names
                column_list = ", ".join(columns)
                cursor.execute(f"SELECT {column_list} FROM {table_name}")
                rows = cursor.fetchall()
                data[table_name] = [dict(row) for row in rows]
            else:
                data[table_name] = []
        except Exception as e:
            print(f"Error loading table {table_name}: {e}")
            data[table_name] = []

    conn.close()
    return data
