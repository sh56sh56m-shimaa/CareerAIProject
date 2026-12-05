"""Assessment screen (design from the Stitch mock-up).

The user picks skills, interests, level and work types. The options come from the
real dataset, so every chip is something the model understands.
"""

from dataclasses import asdict

import streamlit as st

from src.auth_storage import add_assessment
from src.data_loader import get_unique_options
from src.recommendation_engine import MIN_SELECTIONS, UserProfile

from .resources import get_careers, get_recommender
from .state import go_to

LEVELS = ["Beginner", "Intermediate", "Advanced"]
# Popular skills first (like the design), then the rest alphabetically.
POPULAR_SKILLS = ["Python", "Java", "C++", "HTML", "CSS", "JavaScript", "SQL", "React", "Flutter",
                  "Machine Learning", "Data Analysis", "Networking", "Linux", "Git", "UI/UX Design",
                  "Excel", "Statistics", "Mathematics", "Security", "Docker", "AWS"]
WORK_ICONS = {"Programming": ":material/code:", "Analysis": ":material/monitoring:",
              "Design": ":material/palette:", "Research": ":material/science:",
              "Infrastructure": ":material/lan:", "Security": ":material/shield:"}
WORK_ORDER = ["Programming", "Analysis", "Design", "Research", "Infrastructure", "Security"]


def _ordered_skills(all_skills):
    first = [s for s in POPULAR_SKILLS if s in all_skills]
    return first + sorted(s for s in all_skills if s not in first)


def _clear_form() -> None:
    for key in ("as_skills", "as_interests", "as_work", "as_search"):
        st.session_state[key] = [] if key != "as_search" else ""
    st.session_state["as_level"] = LEVELS[0]
    st.session_state["as_message"] = None


def _chips(items) -> str:
    return "".join(f"<span class='sel-chip'>{i}</span>" for i in items) or \
        "<span class='sel-empty'>Nothing selected yet</span>"


def _submit(pages) -> None:
    profile = UserProfile(skills=list(st.session_state["as_skills"]),
                          interests=list(st.session_state["as_interests"]),
                          level=st.session_state["as_level"],
                          work_types=list(st.session_state["as_work"]))
    recommender = get_recommender()
    valid, message = recommender.validate_profile(profile)
    if not valid:
        st.session_state["as_message"] = ("error", message)
        return
    st.session_state["profile"] = profile
    results = recommender.recommend(profile)
    st.session_state["results"] = results
    history = add_assessment(st.session_state["user"]["email"], asdict(profile), results)
    if history is not None:
        st.session_state["user"]["assessment_history"] = history
    if "results" in pages:
        go_to("results")
    else:
        st.session_state["as_message"] = (
            "ok", "Your profile is saved and the recommendations are ready. "
                  "The Results screen is built in the next step.")


def render_assessment(pages) -> None:
    careers = get_careers()
    skill_options = _ordered_skills(get_unique_options(careers, "required_skills"))
    interest_options = get_unique_options(careers, "related_interests")
    st.session_state.setdefault("as_skills", [])
    st.session_state.setdefault("as_interests", [])
    st.session_state.setdefault("as_work", [])
    st.session_state.setdefault("as_level", LEVELS[0])
    st.session_state.setdefault("as_message", None)

    skills, interests = st.session_state["as_skills"], st.session_state["as_interests"]
    total = len(skills) + len(interests)
    enough = total >= MIN_SELECTIONS

    head, density = st.columns([3.2, 1], vertical_alignment="center")
    head.markdown("<div class='kicker'>STEP 1 OF 2: PROFILE MAPPING</div>"
                  "<div class='page-title'>Career Assessment</div>"
                  "<div class='page-sub'>Tell us about yourself to discover the most suitable career "
                  "paths tailored to your capabilities.</div>", unsafe_allow_html=True)
    density.markdown(f"<div class='density'><small>Profile Density</small><b>{total} Items Selected</b></div>",
                     unsafe_allow_html=True)

    if enough:
        st.markdown("<div class='notice ok'><div>Great - you have enough information. Press "
                    "<b>Get Recommendations</b> when you are ready.</div><span>Requirement met</span></div>",
                    unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='notice'><div>Please select at least {MIN_SELECTIONS} items in total (skills "
                    "and interests) so our recommendation engine can construct an authentic pathway "
                    "match.</div><span>Minimum Requirement</span></div>", unsafe_allow_html=True)

    with st.container(key="assess_card"):
        # ---- skills
        st.markdown(f"<div class='sec-row'><h3><i></i>Technical skills</h3><b>{len(skills)} added</b></div>"
                    "<p class='sec-sub'>Select all the technical skills you currently possess or have studied.</p>",
                    unsafe_allow_html=True)
        query = st.text_input("Search skills", key="as_search", placeholder="Search and choose skills you have...",
                              label_visibility="collapsed").strip().lower()
        st.markdown(f"<div class='mini'>ACTIVE TECHNICAL STACK</div><div class='sel-box'>{_chips(skills)}</div>"
                    "<div class='mini'>AVAILABLE CATALOG</div>", unsafe_allow_html=True)
        shown = [s for s in skill_options if not query or query in s.lower() or s in skills]
        if query and not any(query in s.lower() for s in shown):
            st.caption("No skill matches your search.")
        st.pills("Skills", shown, selection_mode="multi", key="as_skills", label_visibility="collapsed")
        st.markdown("<hr>", unsafe_allow_html=True)

        # ---- interests
        st.markdown(f"<div class='sec-row'><h3><i></i>Interests &amp; Domain Preferences</h3>"
                    f"<b>{len(interests)} added</b></div><p class='sec-sub'>Explore tech ecosystems that "
                    "pique your curiosity or career aspirations.</p>"
                    f"<div class='mini'>SELECTED INTERESTS</div><div class='sel-box'>{_chips(interests)}</div>"
                    "<div class='mini'>DOMAIN CATALOG</div>", unsafe_allow_html=True)
        st.pills("Interests", interest_options, selection_mode="multi", key="as_interests",
                 label_visibility="collapsed")
        st.markdown("<hr>", unsafe_allow_html=True)

        # ---- level
        st.markdown("<div class='sec-row'><h3><i></i>Knowledge level</h3></div><p class='sec-sub'>"
                    "Where do you place your general foundational understanding and practical proficiency?</p>",
                    unsafe_allow_html=True)
        st.segmented_control("Level", LEVELS, key="as_level", required=True, label_visibility="collapsed")
        st.markdown("<hr>", unsafe_allow_html=True)

        # ---- work types
        st.markdown("<div class='sec-row'><h3><i></i>Preferred work type <em>(optional)</em></h3></div>"
                    "<p class='sec-sub'>Which functional paradigms reflect the work environments you excel in?</p>",
                    unsafe_allow_html=True)
        work_options = [w for w in WORK_ORDER if w in get_unique_options(careers, "work_types")]
        st.pills("Work type", work_options, selection_mode="multi", key="as_work",
                 format_func=lambda w: f"{WORK_ICONS.get(w, '')} {w}".strip(), label_visibility="collapsed")

        # ---- actions
        left, right = st.columns([3, 1.1], vertical_alignment="center")
        left.button("Clear form", key="as_clear", type="tertiary", on_click=_clear_form)
        right.button("Get Recommendations  →", key="as_submit", type="primary", width="stretch",
                     on_click=_submit, args=(pages,))
        message = st.session_state["as_message"]
        if message:
            (st.error if message[0] == "error" else st.success)(message[1])
