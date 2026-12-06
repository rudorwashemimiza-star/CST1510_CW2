"""Displays and manages the records shown on the Data page."""

import sqlite3
import streamlit as st

# Imports the functions needed to access and search the database
from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login


# Sets up the page and check that the user is logged in
st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")

# Connects to the database
conn = None

try:
    conn = connect_database()

    # Gets all the records from the database
    df = get_all_records(conn)

    # Allows the user to choose a column and search for records
    left, right = st.columns([1, 2])
    search_column = left.selectbox("Search in column", get_columns(conn))
    search_text = right.text_input("Search for")

    if search_text:
        df = search_records(conn, search_column, search_text)

    # Checks whether any records were found
    if df.empty:
        st.info("No records found. Try a different search.")

    else:
        # Allows the user to sort the records
        sort_column = st.selectbox("Sort by", df.columns)
        largest_first = st.checkbox("Largest first", value=True)

        df = df.sort_values(
            sort_column,
            ascending=not largest_first
        )

        # Displays the records and total number of rows
        st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
        st.dataframe(df, hide_index=True)

except sqlite3.Error:
    st.error("There was a problem accessing the database.")

except Exception:
    st.error("Something went wrong while loading the data.")

finally:
    # Closes the database connection
    if conn is not None:
        conn.close()