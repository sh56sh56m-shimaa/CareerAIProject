"""CareerPath AI - Streamlit entry point.

Only navigation lives here. Screens are in `ui/`, the Machine Learning and
account logic is in `src/`.  Run with:  streamlit run app.py
"""

import streamlit as st

from src.data_loader import DatasetError

from ui.auth_pages import render_login, render_signup
from ui.about_page import render_about
from ui.assessment_page import render_assessment
from ui.chat_page import render_chat
from ui.home_page import render_home
from ui.profile_page import render_profile
from ui.results_page import render_results
from ui.sidebar import render_sidebar
from ui.state import enforce_access, init_state, is_logged_in
from ui.theme import LOGO_PATH, app_layout, apply_theme

st.set_page_config(page_title="CareerPath AI",
                   page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else None,
                   layout="wide")

# Screens that appear in the sidebar once the user is logged in
# (we add one entry here every time we build a new screen).
APP_RENDERERS = {"home": lambda: render_home(set(APP_RENDERERS)),
                 "assessment": lambda: render_assessment(set(APP_RENDERERS)),
                 "results": lambda: render_results(set(APP_RENDERERS)),
                 "chat": lambda: render_chat(set(APP_RENDERERS)),
                 "about": lambda: render_about(set(APP_RENDERERS)),
                 "profile": render_profile}
# Order and labels of the sidebar links (only screens that already exist are shown).
NAV_ITEMS = {"home": "Home", "assessment": "Assessment", "results": "Results",
             "chat": "AI Chat", "about": "About Project", "profile": "Profile"}
AUTH_RENDERERS = {"login": render_login, "signup": render_signup}

init_state()
enforce_access(APP_RENDERERS)
apply_theme(hide_sidebar=not is_logged_in())

if is_logged_in():
    app_layout(st.session_state["user"]["full_name"])
    render_sidebar({key: label for key, label in NAV_ITEMS.items() if key in APP_RENDERERS})
    try:
        APP_RENDERERS[st.session_state["page"]]()
    except DatasetError as error:
        st.error(f"Could not load the career dataset: {error}")
else:
    AUTH_RENDERERS[st.session_state["page"]]()
