"""Log In and Sign Up screens (design from the Stitch mock-ups)."""

import streamlit as st

from src.auth_storage import ROLES, authenticate, password_strength, register_user

from .state import go_to, login_user
from .theme import auth_layout

FOOTER = "Recommendations are suggestions, not guarantees of career success."


def _strength_bar(password: str) -> None:
    """Four-segment password strength indicator with a short hint."""
    score, _ = password_strength(password or "")
    segments = "".join(
        f'<span class="on-{score}"></span>' if i < score else "<span></span>" for i in range(4))
    st.markdown(f'<div class="strength-row"><div class="strength">{segments}</div>'
                '<div class="strength-hint">Use 8+ characters with a number</div></div>',
                unsafe_allow_html=True)


def render_login() -> None:
    auth_layout()
    with st.container(key="auth_card"):
        st.markdown('<div class="auth-title">Welcome back</div>'
                    '<div class="auth-sub">Sign in to access your saved career recommendations '
                    'and skill profile.</div>', unsafe_allow_html=True)
        email = st.text_input("Email address", key="login_email",
                              placeholder="student@university.edu")
        password = st.text_input("Password", type="password", key="login_password",
                                 placeholder="Enter your password")
        if st.button("Log In", type="primary", width="stretch", key="login_submit"):
            if not email.strip() or not password:
                st.error("Please enter your email and password.")
            else:
                user = authenticate(email, password)
                if user:
                    login_user(user)
                    st.rerun()
                else:
                    st.error("Incorrect email or password.")
        st.button("Don't have an account? Sign up", type="tertiary", key="to_signup",
                  on_click=go_to, args=("signup",))
    st.markdown(f'<div class="disclaimer">{FOOTER}</div>', unsafe_allow_html=True)


def render_signup() -> None:
    auth_layout()
    with st.container(key="auth_card"):
        st.markdown('<span class="badge-start">GET STARTED</span>'
                    '<div class="auth-title">Create your account</div>'
                    '<div class="auth-sub">Start discovering tech career paths tailored to your '
                    'skills and interests.</div>', unsafe_allow_html=True)
        full_name = st.text_input("Full Name", key="signup_name", placeholder="Alex Morgan")
        email = st.text_input("Email address", key="signup_email",
                              placeholder="alex.morgan@university.edu")
        role = st.segmented_control("Current Status / Role", ROLES, default=ROLES[0],
                                    required=True, key="signup_role")
        password = st.text_input("Password", type="password", key="signup_password",
                                 placeholder="Create a strong password", live=True)
        _strength_bar(password)
        if st.button("Create Account", type="primary", width="stretch", key="signup_submit"):
            created, message = register_user(full_name, email, password, role or ROLES[0])
            if created:
                user = authenticate(email, password)
                if user:
                    login_user(user)
                    st.rerun()
            else:
                st.error(message)
        st.button("Already have an account? Log in", type="tertiary", key="to_login",
                  on_click=go_to, args=("login",))
    st.markdown(f'<div class="disclaimer">{FOOTER}</div>', unsafe_allow_html=True)
