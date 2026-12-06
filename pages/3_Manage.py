
"""Allows users to add, edit and delete records."""

import sqlite3
import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login


# Set up the page and check that the user is logged in
st.set_page_config(page_title="Manage", layout="wide")
require_login()

st.title("Manage the data")

conn = None

try:
    # Connect to the database and get the records
    conn = connect_database()
    df = get_all_records(conn)

    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")

    else:
        # Check which columns contain numbers
        columns = get_columns(conn)
        is_number = {
            column: pd.api.types.is_numeric_dtype(df[column])
            for column in columns
        }

        # Creates tabs for the different operations
        add_tab, edit_tab, delete_tab = st.tabs(
            ["Add a row", "Edit a value", "Delete a row"]
        )

        # Add a new record
        with add_tab:
            with st.form("add_form"):
                values = {}

                for column in columns:
                    if is_number[column]:
                        values[column] = st.number_input(column, value=0.0)
                    else:
                        values[column] = st.text_input(column)

                if st.form_submit_button("Add row"):
                    if any(
                        isinstance(value, str) and value.strip() == ""
                        for value in values.values()
                    ):
                        st.warning("Please fill in all the fields.")
                    else:
                        add_record(conn, values)
                        st.success("Row added successfully.")

        # Edit an existing record
        with edit_tab:
            row_id = st.number_input("Row ID",min_value=1,step=1,key="edit_id")

            column = st.selectbox("Column to change",columns,key="edit_col")

            if is_number[column]:
                new_value = st.number_input("New value",value=0.0,key="edit_number")
            else:
                new_value = st.text_input("New value",key="edit_text")

            if st.button("Save change"):
                if not is_number[column] and new_value.strip() == "":
                    st.warning("Please enter a value.")
                elif update_record(conn, int(row_id), column, new_value):
                    st.success("Record updated successfully.")
                else:
                    st.error("No record found with that ID.")

        # Delete an existing record
        with delete_tab:
            delete_id = st.number_input("Row ID of the record to delete",min_value=1,step=1,key="delete_id")

            sure = st.checkbox("Yes, I want to delete this record.")

            if st.button("Delete row", disabled=not sure):
                if delete_record(conn, int(delete_id)):
                    st.success("Record deleted successfully.")
                else:
                    st.error("No record found with that ID.")

except sqlite3.Error:
    st.error("There was a problem accessing the database.")

except Exception:
    st.error("Something went wrong while managing the records.")

finally:
    # Close the database connection
    if conn is not None:
        conn.close()