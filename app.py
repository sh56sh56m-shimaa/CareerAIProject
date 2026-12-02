"""CareerPath AI - Streamlit entry point.

Only navigation lives here. Screens are in `ui/`, the Machine Learning and
account logic is in `src/`.  Run with:  streamlit run app.py
"""

import streamlit as st

from ui.auth_pages import render_login, render_signup
from ui.home_page import render_home
from ui.sidebar import render_sidebar
from ui.state import enforce_access, init_state, is_logged_in
from ui.theme import LOGO_PATH, apply_theme

st.set_page_config(page_title="CareerPath AI",
                   page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else None,
                   layout="wide")

# Screens that appear in the sidebar once the user is logged in
# (we add one entry here every time we build a new screen).
APP_PAGES = {"home": "Home"}
APP_RENDERERS = {"home": render_home}
AUTH_RENDERERS = {"login": render_login, "signup": render_signup}

init_state()
enforce_access(APP_PAGES)
apply_theme(hide_sidebar=not is_logged_in())

if is_logged_in():
    render_sidebar(APP_PAGES)
    APP_RENDERERS[st.session_state["page"]]()
else:
    AUTH_RENDERERS[st.session_state["page"]]()
