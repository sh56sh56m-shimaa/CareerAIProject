"""Account, saved assessment profile, and assessment history."""

from datetime import datetime
from html import escape

import streamlit as st

from src.auth_storage import ROLES, change_password, update_user_profile
from src.recommendation_engine import UserProfile

from .state import go_to, logout


def _value(profile, key: str, default):
    if isinstance(profile, dict):
        return profile.get(key, default)
    return getattr(profile, key, default) if profile is not None else default


def _format_date(value: str) -> str:
    if not value:
        return "Date unavailable"
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return "Date unavailable"
    return parsed.astimezone().strftime("%b %d, %Y")


def _initials(name: str) -> str:
    parts = [part for part in name.split() if part]
    return "".join(part[0] for part in parts[:2]).upper() or "?"


def _toggle_edit_profile() -> None:
    st.session_state["profile_edit_open"] = not st.session_state.get("profile_edit_open", False)


def _save_profile_edit() -> None:
    user = st.session_state["user"]
    name = st.session_state.get("profile_edit_name", "")
    role = st.session_state.get("profile_edit_role", "")
    updated, message = update_user_profile(user.get("email", ""), name, role)
    st.session_state["profile_notice"] = (updated, message)
    if updated:
        user["full_name"] = name.strip()
        user["role"] = role
        st.session_state["profile_edit_open"] = False


def _toggle_password_form() -> None:
    st.session_state["password_form_open"] = not st.session_state.get("password_form_open", False)


def _save_password() -> None:
    user = st.session_state["user"]
    new_password = st.session_state.get("profile_new_password", "")
    confirm = st.session_state.get("profile_confirm_password", "")
    if new_password != confirm:
        st.session_state["password_notice"] = (False, "New passwords do not match.")
        return
    updated, message = change_password(
        user.get("email", ""),
        st.session_state.get("profile_current_password", ""),
        new_password,
    )
    st.session_state["password_notice"] = (updated, message)
    if updated:
        st.session_state["password_form_open"] = False
        for key in ("profile_current_password", "profile_new_password", "profile_confirm_password"):
            st.session_state[key] = ""


def _view_assessment(index: int) -> None:
    history = st.session_state["user"].get("assessment_history", [])
    if not isinstance(history, list) or not 0 <= index < len(history):
        st.session_state["profile_notice"] = (False, "That assessment record is no longer available.")
        return
    assessment = history[index]
    profile_data = assessment.get("profile", {})
    results = assessment.get("results", [])
    if not isinstance(profile_data, dict) or not isinstance(results, list):
        st.session_state["profile_notice"] = (False, "The saved assessment record is invalid.")
        return
    st.session_state["profile"] = UserProfile(
        skills=list(profile_data.get("skills", [])),
        interests=list(profile_data.get("interests", [])),
        level=str(profile_data.get("level", "Beginner")),
        work_types=list(profile_data.get("work_types", [])),
    )
    st.session_state["results"] = results
    go_to("results")


def _chips(values) -> str:
    if not values:
        return "<span class='profile-empty'>Not provided yet</span>"
    return "".join(f"<span class='profile-chip'>{escape(str(value))}</span>" for value in values)


def _render_edit_form(user: dict) -> None:
    with st.container(key="profile_edit_panel"):
        st.markdown("<div class='profile-section-title'>Edit personal details</div>",
                    unsafe_allow_html=True)
        with st.form("profile_edit_form"):
            st.text_input("Full name", value=user.get("full_name", ""), key="profile_edit_name")
            current_role = user.get("role", ROLES[0])
            role_index = ROLES.index(current_role) if current_role in ROLES else 0
            st.selectbox("Current status / role", ROLES, index=role_index,
                         key="profile_edit_role")
            left, right = st.columns(2)
            left.form_submit_button("Save changes", type="primary", on_click=_save_profile_edit,
                                    width="stretch")
            right.form_submit_button("Cancel", on_click=_toggle_edit_profile, width="stretch")


def _render_password_form() -> None:
    with st.container(key="profile_password_panel"):
        st.markdown("<div class='profile-section-title'>Change password</div>",
                    unsafe_allow_html=True)
        with st.form("profile_password_form", clear_on_submit=True):
            st.text_input("Current password", type="password", key="profile_current_password")
            st.text_input("New password", type="password", key="profile_new_password")
            st.text_input("Confirm new password", type="password", key="profile_confirm_password")
            left, right = st.columns(2)
            left.form_submit_button("Update password", type="primary", on_click=_save_password,
                                    width="stretch")
            right.form_submit_button("Cancel", on_click=_toggle_password_form, width="stretch")


def render_profile() -> None:
    user = st.session_state["user"]
    history = user.get("assessment_history", [])
    if not isinstance(history, list):
        history = []
    current_profile = st.session_state.get("profile")
    current_results = st.session_state.get("results") or []
    latest = history[-1] if history else {}
    saved_profile = latest.get("profile", {}) if isinstance(latest, dict) else {}
    saved_results = latest.get("results", []) if isinstance(latest, dict) else []
    profile = current_profile or saved_profile
    results = current_results or saved_results

    skills = _value(profile, "skills", [])
    interests = _value(profile, "interests", [])
    work_types = _value(profile, "work_types", [])
    level = _value(profile, "level", "Not assessed yet")
    name = user.get("full_name", "Career explorer")
    email = user.get("email", "")
    top_match = results[0] if results else None
    joined = _format_date(user.get("created_at", ""))
    avatar = _initials(name)

    header, edit = st.columns([4, 1], vertical_alignment="center")
    header.markdown(
        "<div class='profile-eyebrow'>ACCOUNT &amp; PREFERENCES</div>"
        "<div class='page-title'>Your Profile</div>"
        "<div class='page-sub'>Manage your personal details, saved skills, and past career assessments.</div>",
        unsafe_allow_html=True,
    )
    edit.button("Edit Profile", key="profile_edit_toggle", icon=":material/edit:",
                on_click=_toggle_edit_profile, width="stretch")

    notice = st.session_state.pop("profile_notice", None)
    if notice:
        (st.success if notice[0] else st.error)(notice[1])
    password_notice = st.session_state.pop("password_notice", None)
    if password_notice:
        (st.success if password_notice[0] else st.error)(password_notice[1])
    if st.session_state.get("profile_edit_open"):
        _render_edit_form(user)

    with st.container(key="profile_hero"):
        identity_left, identity_right = st.columns([2.4, 1], vertical_alignment="center")
        identity_left.markdown(
            f"<div class='profile-identity'><div class='profile-avatar'>{escape(avatar)}</div>"
            f"<div><div class='profile-name'>{escape(name)}"
            f"<span class='profile-role'>{escape(str(user.get('role', 'Member')))}</span></div>"
            f"<div class='profile-meta'>{escape(email) or 'Email unavailable'}"
            f"<span>·</span> Joined {escape(joined)}</div></div></div>",
            unsafe_allow_html=True,
        )
        identity_right.markdown("<div class='profile-account-label'>ACCOUNT STATUS</div>"
                                "<div class='profile-account-value'>Active member</div>",
                                unsafe_allow_html=True)

        stat_history, stat_skills, stat_match = st.columns([1, 1, 1.15], gap="small")
        stat_history.markdown(
            f"<div class='profile-stat'><span class='profile-stat-icon'>▣</span>"
            f"<div><small>HISTORY</small><b>{len(history)} Assessment"
            f"{'s' if len(history) != 1 else ''} Taken</b></div></div>",
            unsafe_allow_html=True,
        )
        stat_skills.markdown(
            f"<div class='profile-stat'><span class='profile-stat-icon'>‹›</span>"
            f"<div><small>CAPABILITIES</small><b>{len(skills)} Active Skills</b></div></div>",
            unsafe_allow_html=True,
        )
        if top_match:
            stat_match.markdown(
                f"<div class='profile-stat profile-stat-dark'><span class='profile-stat-icon'>✦</span>"
                f"<div><small>TOP MATCH</small><b>{escape(top_match['title'])} "
                f"({float(top_match['score']):.1f}%)</b></div></div>",
                unsafe_allow_html=True,
            )
        else:
            stat_match.markdown(
                "<div class='profile-stat profile-stat-dark'><span class='profile-stat-icon'>✦</span>"
                "<div><small>TOP MATCH</small><b>Complete an assessment</b></div></div>",
                unsafe_allow_html=True,
            )

    with st.container(key="profile_saved"):
        title_col, update_col = st.columns([3, 1], vertical_alignment="center")
        title_col.markdown(
            "<div class='profile-section-title'>Saved Skill &amp; Interest Profile</div>"
            "<div class='profile-section-sub'>Used by CareerPath AI to calculate your personalized role recommendations.</div>",
            unsafe_allow_html=True,
        )
        update_col.button("Update in Assessment  →", key="profile_update_assessment",
                          on_click=go_to, args=("assessment",), type="tertiary",
                          width="stretch")
        skill_col, interest_col = st.columns(2, gap="large")
        skill_col.markdown(
            f"<div class='profile-field'><small>TECHNICAL SKILLS</small>"
            f"<div class='profile-chips'>{_chips(skills)}</div></div>"
            f"<div class='profile-field'><small>KNOWLEDGE LEVEL</small>"
            f"<span class='profile-chip profile-level'>{escape(str(level))}</span></div>",
            unsafe_allow_html=True,
        )
        interest_col.markdown(
            f"<div class='profile-field'><small>INTERESTS</small>"
            f"<div class='profile-chips'>{_chips(interests)}</div></div>"
            f"<div class='profile-field'><small>PREFERRED WORK TYPE</small>"
            f"<div class='profile-chips'>{_chips(work_types)}</div></div>",
            unsafe_allow_html=True,
        )

    with st.container(key="profile_history"):
        st.markdown(
            "<div class='profile-section-title'>Assessment History</div>"
            "<div class='profile-section-sub'>Review your past career evaluations and track how your matches evolve.</div>",
            unsafe_allow_html=True,
        )
        if history:
            header_cols = st.columns([1.15, 2, 2.2, 1.1])
            for col, label in zip(header_cols, ("DATE", "SELECTED FOCUS", "TOP RECOMMENDED CAREER", "ACTION")):
                col.markdown(f"<div class='history-heading'>{label}</div>", unsafe_allow_html=True)
            for display_index, assessment in enumerate(reversed(history)):
                record_index = len(history) - display_index - 1
                if not isinstance(assessment, dict):
                    continue
                record_profile = assessment.get("profile", {})
                record_results = assessment.get("results", [])
                if not isinstance(record_profile, dict) or not isinstance(record_results, list):
                    continue
                focus = record_profile.get("interests") or record_profile.get("skills") or []
                focus_text = ", ".join(str(item) for item in focus[:2]) or "Career exploration"
                best = record_results[0] if record_results else {}
                with st.container(key=f"profile_history_row_{display_index}"):
                    date_col, focus_col, career_col, action_col = st.columns([1.15, 2, 2.2, 1.1])
                    date_col.markdown(
                        f"<div class='history-cell'>{escape(_format_date(assessment.get('completed_at', '')))}</div>",
                        unsafe_allow_html=True,
                    )
                    focus_col.markdown(f"<div class='history-cell'>{escape(focus_text)}</div>",
                                       unsafe_allow_html=True)
                    if best:
                        career_col.markdown(
                            f"<div class='history-career'>{escape(best['title'])} — "
                            f"{float(best['score']):.1f}%</div>", unsafe_allow_html=True)
                    else:
                        career_col.markdown("<div class='history-cell'>No result recorded</div>",
                                            unsafe_allow_html=True)
                    action_col.button(
                        "View Results",
                        key=f"profile_history_view_{display_index}",
                        icon=":material/open_in_new:",
                        on_click=_view_assessment,
                        args=(record_index,),
                        type="tertiary",
                        width="stretch",
                    )
        else:
            st.info("No completed assessments have been saved yet. Your history will appear here.")

    password_col, logout_col = st.columns([1, 1], vertical_alignment="center")
    password_col.button("Change Password", key="profile_password_toggle",
                        icon=":material/lock_reset:", on_click=_toggle_password_form)
    logout_col.button("Log Out", key="profile_logout", icon=":material/logout:",
                      on_click=logout, type="secondary")
    if st.session_state.get("password_form_open"):
        _render_password_form()
