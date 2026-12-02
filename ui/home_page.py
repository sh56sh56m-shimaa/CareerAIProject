"""Home screen (temporary welcome version - the full Home is built in the next step)."""

import streamlit as st


def render_home() -> None:
    user = st.session_state["user"]
    first_name = user["full_name"].split()[0]
    st.markdown(f"# Welcome, {first_name} 👋")
    st.write("You are logged in. The full Home screen is the next step we build together.")
