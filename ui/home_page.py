"""Home screen (design from the Stitch mock-up).

Every number on this page comes from the real dataset / model:
the illustration is computed by the recommendation engine for a fixed example profile.
"""

import math

import streamlit as st

from src.data_loader import get_unique_options
from src.recommendation_engine import UserProfile

from .resources import get_careers, get_recommender
from .state import go_to

EXAMPLE_SKILLS = ["Python", "SQL", "Excel", "Statistics"]

_SOON = "This screen is built in the next step."


def _svg_icon(paths: str, size: int = 22) -> str:
    return (f"<svg viewBox='0 0 24 24' width='{size}' height='{size}' fill='none' stroke='currentColor' "
            f"stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'>{paths}</svg>")


ICON_PERSON = "<rect x='4' y='3' width='16' height='18' rx='2'/><circle cx='12' cy='10' r='2.5'/><path d='M7.5 17c.8-2 2.4-3 4.5-3s3.7 1 4.5 3'/>"
ICON_HUB = "<circle cx='12' cy='12' r='2.2'/><circle cx='5' cy='6' r='1.8'/><circle cx='19' cy='6' r='1.8'/><circle cx='5' cy='18' r='1.8'/><circle cx='19' cy='18' r='1.8'/><path d='M6.5 7l4 3.5M17.5 7l-4 3.5M6.5 17l4-3.5M17.5 17l-4-3.5'/>"
ICON_TROPHY = "<path d='M8 4h8v5a4 4 0 0 1-8 0V4z'/><path d='M8 6H5v1a3 3 0 0 0 3 3M16 6h3v1a3 3 0 0 1-3 3'/><path d='M12 13v4M8.5 20h7'/>"
ICON_CHAT = "<path d='M4 5h12v9H8l-4 3V5z'/><path d='M18 9h2v9l-3-2h-6v-2'/>"
ICON_CHECK = "<circle cx='12' cy='12' r='9'/><path d='m8 12.5 2.8 2.8L16 10'/>"
ICON_SPARK = "<path d='M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3z'/>"


def _cosine_card(example: dict) -> str:
    """Dark illustration card: the angle between a profile vector and a career vector.

    The angle is real: theta = arccos(cosine similarity) for the example profile.
    """
    cos_value = min(1.0, max(0.0, example["score"] / 100))
    theta = math.degrees(math.acos(cos_value))
    a1, a2 = math.radians(8), math.radians(8) + math.radians(theta)
    ox, oy = 34, 176

    def point(angle, length):
        return ox + length * math.cos(angle), oy - length * math.sin(angle)

    cx, cy = point(a1, 275)
    px, py = point(a2, 235)
    s1x, s1y = point(a1, 78)
    s2x, s2y = point(a2, 78)
    mx, my = point((a1 + a2) / 2, 112)
    svg = (
        "<svg viewBox='0 0 360 200' width='100%' xmlns='http://www.w3.org/2000/svg'>"
        f"<line x1='{ox}' y1='{oy}' x2='345' y2='{oy}' stroke='rgba(255,255,255,.18)'/>"
        f"<line x1='{ox}' y1='{oy}' x2='{ox}' y2='14' stroke='rgba(255,255,255,.18)'/>"
        f"<line x1='{ox}' y1='{oy}' x2='{cx:.1f}' y2='{cy:.1f}' stroke='#5AA2FF' stroke-width='2' stroke-dasharray='3 5'/>"
        f"<line x1='{ox}' y1='{oy}' x2='{px:.1f}' y2='{py:.1f}' stroke='#fff' stroke-width='2.5'/>"
        f"<path d='M {s1x:.1f} {s1y:.1f} A 78 78 0 0 0 {s2x:.1f} {s2y:.1f}' fill='none' stroke='#9CC4FF' stroke-width='1.5'/>"
        f"<circle cx='{cx:.1f}' cy='{cy:.1f}' r='5' fill='#5AA2FF'/>"
        f"<circle cx='{px:.1f}' cy='{py:.1f}' r='6' fill='#fff'/>"
        f"<text x='{px + 12:.1f}' y='{py - 4:.1f}' fill='#fff' font-size='11'>Your profile</text>"
        f"<text x='{cx - 4:.1f}' y='{cy - 12:.1f}' fill='#BBD6FF' font-size='11' text-anchor='end'>{example['title']}</text>"
        f"<text x='{mx + 6:.1f}' y='{my + 4:.1f}' fill='#CFE3FF' font-size='11' font-family='monospace'>θ = {theta:.1f}°</text>"
        "</svg>")
    return (
        "<div class='cos-card'><div class='cos-head'><span>VECTOR_COSINE_SIM</span><i></i></div>"
        f"{svg}<div class='cos-foot'><div><small>Example top match</small><b>{example['title']}</b></div>"
        f"<span class='cos-pill'>{example['score']:.1f}%</span></div>"
        f"<div class='cos-note'>Example profile: {', '.join(EXAMPLE_SKILLS)} &middot; cos θ = {cos_value:.2f}</div></div>")


def _nav_button(label, target, pages, key, **options):
    """Button that opens another screen (disabled until that screen exists)."""
    ready = target in pages
    st.button(label, key=key, on_click=go_to, args=(target,), disabled=not ready,
              help=None if ready else _SOON, **options)


def _hero(user, example, pages):
    first = user["full_name"].split()[0]
    with st.container(key="hero"):
        left, right = st.columns([1.1, 1], vertical_alignment="center", gap="large")
        with left:
            st.markdown(
                f"<span class='hero-badge'>{_svg_icon(ICON_SPARK, 14)} ALGORITHMIC CAREER INTELLIGENCE</span>"
                "<div class='hero-title'>Find the tech career that fits you</div>"
                f"<div class='hero-sub'>Welcome, {first}. Tell us your skills and interests and our Machine "
                "Learning model will suggest the three most relevant career paths, along with what you "
                "can learn next.</div>", unsafe_allow_html=True)
            with st.container(horizontal=True, key="hero_actions", gap="small"):
                _nav_button("Get Career Recommendations  →", "assessment", pages, "hero_assess",
                            type="primary", width="content")
                _nav_button("View Methodology", "about", pages, "hero_method", type="tertiary",
                            icon=":material/menu_book:", width="content")
            _nav_button("Start AI Career Chat", "chat", pages, "hero_chat", type="secondary",
                        icon=":material/forum:", width="content")
        with right:
            st.markdown(_cosine_card(example), unsafe_allow_html=True)


def _workflow():
    cards = [
        (ICON_PERSON, "01", "Tell us about you",
         "Choose your skills, interests, knowledge level and preferred work type through our "
         "structured questionnaire.", "Personal input"),
        (ICON_HUB, "02", "The model compares",
         "TF-IDF turns your profile and each career into numbers; cosine similarity measures how "
         "close they are in high-dimensional space.", "Vector embedding"),
        (ICON_TROPHY, "03", "Get your top 3",
         "See match scores, the skills you already have, and the skills you still need, with "
         "suggested technologies and next steps to learn.", "Actionable next steps"),
    ]
    st.markdown("<div class='section-head'><div><div class='kicker'>SYSTEM WORKFLOW</div>"
                "<div class='section-title'>How it works</div></div>"
                "<div class='mono-note'>STEP 01 — 03</div></div>", unsafe_allow_html=True)
    for column, (icon, number, title, text, foot) in zip(st.columns(3, gap="medium"), cards):
        column.markdown(
            f"<div class='step-card'><div class='step-top'><div class='step-icon'>{_svg_icon(icon)}</div>"
            f"<span class='step-num'>{number}</span></div><h4>{title}</h4><p>{text}</p>"
            f"<div class='step-foot'>{foot} &rsaquo;</div></div>", unsafe_allow_html=True)


def _chat_banner(pages):
    with st.container(key="chat_banner"):
        text_col, button_col = st.columns([5, 1.2], vertical_alignment="center")
        text_col.markdown(
            f"<div class='banner'><div class='banner-icon'>{_svg_icon(ICON_CHAT, 26)}</div><div>"
            "<span class='banner-pill'>INSTANT ASSISTANCE</span>"
            "<div class='banner-title'>Need Instant Advice? Ask CareerPath AI Chat</div>"
            "<div class='banner-text'>Chat with our career assistant to understand your results, find "
            "skill gaps and explore what to learn next.</div></div></div>", unsafe_allow_html=True)
        with button_col:
            _nav_button("Open AI Chat", "chat", pages, "banner_chat", type="primary",
                        icon=":material/play_arrow:", width="stretch")


def _coverage(careers):
    chips = ["DevOps", "Data Science", "Cybersecurity", f"+{max(len(careers) - 3, 0)} more"]
    chips_html = "".join(f"<span class='chip'>{c}</span>" for c in chips)
    left, right = st.columns([1.05, 1], gap="medium")
    left.markdown(
        "<div class='cover-card'><div class='kicker'>DOMAIN COVERAGE</div>"
        "<div class='cover-title'>Engineered for Technical Disciplines</div>"
        f"<p>From Web and Mobile Development to Data Science, Cybersecurity, Cloud and Embedded "
        f"Systems, our curated dataset covers {len(careers)} foundational and emerging technical "
        f"careers.</p><div>{chips_html}</div></div>", unsafe_allow_html=True)
    right.markdown(
        "<div class='cover-card dark'><div class='kicker'>TRANSPARENT AI</div>"
        "<div class='cover-title'>Zero Black Box Mystery</div>"
        "<p>Every score comes from term weights and cosine similarity, so you can clearly trace which "
        "of your skills triggered each match.</p>"
        f"<div class='cover-foot'>{_svg_icon(ICON_CHECK, 16)} Deterministic scikit-learn ML pipeline</div>"
        "</div>", unsafe_allow_html=True)


def _stats(careers):
    skills = len(get_unique_options(careers, "required_skills"))
    st.markdown(
        "<div class='stats'>"
        f"<div><b>{len(careers)}</b><span>Career paths</span></div><i></i>"
        f"<div><b>{skills}</b><span>Skills covered</span></div><i></i>"
        "<div class='accent'><b>TF-IDF</b><span>Curated educational dataset</span></div></div>"
        "<div class='home-foot'>Recommendations are suggestions, not guarantees of career success.</div>",
        unsafe_allow_html=True)


def render_home(pages) -> None:
    """`pages` = the set of screens that already exist (their buttons are enabled)."""
    careers = get_careers()
    example = get_recommender().recommend(UserProfile(skills=EXAMPLE_SKILLS))[0]
    _hero(st.session_state["user"], example, pages)
    _workflow()
    _chat_banner(pages)
    _coverage(careers)
    _stats(careers)
