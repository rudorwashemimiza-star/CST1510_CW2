
import sqlite3
import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user


st.set_page_config(page_title="CST1510 Data App", layout="wide")

init_session()

conn = None

try:
    conn = connect_database()
    create_user_table(conn)

    st.title("CST1510 Data App")
    st.write("Welcome to the application.")

    if st.session_state["logged_in"]:
        st.success(f"Logged in as {st.session_state['username']}")

        st.write("Select a page from the menu to get started.")

        if st.button("Log out"):
            log_out()
            st.rerun()

    else:
        login, register = st.tabs(["Login", "Register"])

        with login:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")

                submitted = st.form_submit_button("Login")

            if submitted:
                username = username.strip()

                if not username or not password:
                    st.warning("Please enter your username and password.")

                else:
                    success, message = login_user(conn, username, password)

                    if success:
                        user = get_user(conn, username)

                        if user is not None:
                            log_in(user[1], user[3])
                            st.rerun()
                        else:
                            st.error("Account not found. Please try again.")
                    else:
                        st.error(message)

        with register:
            with st.form("register_form"):
                new_username = st.text_input("Username")
                new_password = st.text_input("Password", type="password")
                confirm_password = st.text_input("Confirm password", type="password")

                registered = st.form_submit_button("Create account")

            if registered:
                new_username = new_username.strip()

                if not new_username or not new_password or not confirm_password:
                    st.warning("Please fill in all the fields.")

                elif new_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    success, message = register_user(
                        conn, new_username, new_password
                    )

                    if success:
                        st.success(message)
                    else:
                        st.error(message)

except sqlite3.Error as e:
    st.error(f"Database error: {e}")

finally:
    if conn is not None:
        conn.close()
