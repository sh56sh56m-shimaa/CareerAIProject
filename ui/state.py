"""Session-state helpers shared by all pages."""

import streamlit as st

AUTH_PAGES = {"login", "signup"}


def init_state() -> None:
    """Create the session keys the first time the app runs."""
    st.session_state.setdefault("page", "login")
    st.session_state.setdefault("user", None)
    st.session_state.setdefault("results", None)
    st.session_state.setdefault("profile", None)
    st.session_state.setdefault("chat", [])


def is_logged_in() -> bool:
    return st.session_state.get("user") is not None


def go_to(page: str) -> None:
    """Callback for buttons: change page on the next run."""
    st.session_state["page"] = page


def login_user(user: dict) -> None:
    st.session_state["user"] = user
    st.session_state["page"] = "home"


def logout() -> None:
    for key in ("user", "results", "profile"):
        st.session_state[key] = None
    st.session_state["chat"] = []
    st.session_state["page"] = "login"


def enforce_access(valid_pages) -> None:
    """Send visitors to the right place: login screens when logged out, app when logged in."""
    page = st.session_state["page"]
    if not is_logged_in():
        if page not in AUTH_PAGES:
            st.session_state["page"] = "login"
    elif page in AUTH_PAGES or page not in valid_pages:
        st.session_state["page"] = "home"
