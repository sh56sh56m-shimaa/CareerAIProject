"""Left navigation sidebar (shown only when the user is logged in)."""

import streamlit as st

from .state import go_to, logout
from .theme import logo_img_tag


NAV_ICONS = {"home": ":material/home:", "assessment": ":material/assignment:",
             "results": ":material/insights:", "chat": ":material/forum:",
             "about": ":material/info:", "profile": ":material/person:"}


def _initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def render_sidebar(nav_items: dict) -> None:
    """`nav_items` maps page key -> label, in the order they appear."""
    user = st.session_state["user"]
    page = st.session_state["page"]
    with st.sidebar:
        st.markdown(f'<div class="brand">{logo_img_tag()}<div><b>CareerPath AI</b>'
                    '<small>Smart career guidance</small></div></div><div class="nav-gap"></div>',
                    unsafe_allow_html=True)
        for key, label in nav_items.items():
            st.button(label, key=f"nav_{key}", on_click=go_to, args=(key,), width="stretch",
                      icon=NAV_ICONS.get(key))
        if page in nav_items:  # highlight the current page
            st.markdown(f"<style>section[data-testid='stSidebar'] .st-key-nav_{page} button "
                        "{ background: #1565E8 !important; color: #fff !important; "
                        "box-shadow: 0 6px 16px rgba(21,101,232,.35); }</style>",
                        unsafe_allow_html=True)
        st.markdown("---")
        st.markdown(f'<div class="user-chip"><div class="avatar">{_initials(user["full_name"])}</div>'
                    f'<div><b>{user["full_name"]}</b><small>{user["role"]}</small></div></div>',
                    unsafe_allow_html=True)
        st.button("Log out", key="logout_btn", on_click=logout)
        st.markdown('<div class="side-note">Recommendations are suggestions, not guarantees.</div>',
                    unsafe_allow_html=True)
