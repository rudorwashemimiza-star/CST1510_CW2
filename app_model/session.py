
import streamlit as st


def init_session():
    """Initialises the session variables if they do not exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False

    if "username" not in st.session_state:
        st.session_state["username"] = ""

    if "role" not in st.session_state:
        st.session_state["role"] = ""


def log_in(username, role):
    """Stores the logged-in user's details."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Clears the user's session details when they log out."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Checks that the user is logged in before accessing the page."""
    init_session()

    if not st.session_state["logged_in"] or not st.session_state["username"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()

    st.sidebar.write(
        f"Logged in as **{st.session_state['username']}**"
    )
