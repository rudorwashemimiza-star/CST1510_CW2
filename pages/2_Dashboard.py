
"""Displays statistics and charts based on the database records."""

import sqlite3
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login


# Sets up the page and check that the user is logged in
st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")

conn = None

try:
    # Connects to the database and retrievs the records
    conn = connect_database()
    df = get_all_records(conn)

    if df.empty:
        st.info("The database is empty. Run `python load_data.py` first.")

    else:
        # Finds the text and numerical columns
        text_columns = list(df.select_dtypes(exclude="number").columns)
        number_columns = [
            column for column in df.select_dtypes("number").columns
            if column != "row_id"
        ]

        # Checks that the dataset has columns to use
        if not text_columns or not number_columns:
            st.warning("There are not enough columns to display the dashboard.")

        else:
            # Lets the user choose what information to analyse
            category = st.sidebar.selectbox(
                "Group by",
                text_columns
            )

            value = st.sidebar.selectbox(
                "Measure",
                number_columns
            )

            # Filters the records using the selected category
            choices = sorted(df[category].dropna().unique())

            chosen = st.sidebar.multiselect(
                f"Show these {category} values",
                choices,
                default=choices
            )

            df = df[df[category].isin(chosen)].dropna(subset=[value])

            if df.empty:
                st.warning("No rows match these filters.")

            else:
                # Displays the main statistics
                c1, c2, c3 = st.columns(3)

                c1.metric("Rows", len(df))
                c2.metric(f"Average {value}", round(df[value].mean(), 2))
                c3.metric(f"Highest {value}", df[value].max())

                # Displays charts showing the selected data
                left, right = st.columns(2)

                left.subheader(f"Rows per {category}")
                left.bar_chart(df[category].value_counts())

                right.subheader(f"Average {value} per {category}")
                right.bar_chart(df.groupby(category)[value].mean())

                # Displays a line chart of the selected values
                st.subheader(f"Every row: {value}")
                st.line_chart(df[value].reset_index(drop=True))

except sqlite3.Error:
    st.error("There was a problem accessing the database.")

except Exception:
    st.error("Something went wrong while loading the dashboard.")

finally:
    # Close the database connection
    if conn is not None:
        conn.close()