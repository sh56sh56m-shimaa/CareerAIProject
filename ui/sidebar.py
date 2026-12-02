"""Left navigation sidebar (shown only when the user is logged in)."""

import streamlit as st

from .state import logout
from .theme import logo_img_tag


def _initials(name: str) -> str:
    parts = [p for p in name.split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def _sync_nav(label_to_key: dict) -> None:
    st.session_state["page"] = label_to_key[st.session_state["nav"]]


def render_sidebar(pages: dict) -> None:
    """`pages` maps page key -> label, in the order they should appear."""
    user = st.session_state["user"]
    label_to_key = {label: key for key, label in pages.items()}
    with st.sidebar:
        st.markdown(f'<div class="brand">{logo_img_tag()}<div><b>CareerPath AI</b>'
                    '<small>Smart career guidance</small></div></div>', unsafe_allow_html=True)
        st.markdown("---")
        st.session_state["nav"] = pages[st.session_state["page"]]
        st.radio("Navigation", list(pages.values()), key="nav", label_visibility="collapsed",
                 on_change=_sync_nav, args=(label_to_key,))
        st.markdown("---")
        st.markdown(f'<div class="user-chip"><div class="avatar">{_initials(user["full_name"])}</div>'
                    f'<div><b>{user["full_name"]}</b><small>{user["role"]}</small></div></div>',
                    unsafe_allow_html=True)
        st.button("Log out", key="logout_btn", on_click=logout)
