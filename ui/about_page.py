"""About Project screen (design from the Stitch mock-up).

Text describes what the project really does. Counts (careers, features)
are read from the real dataset and the fitted TF-IDF model.
"""

import streamlit as st

from .resources import get_careers, get_recommender
from .state import go_to

OBJECTIVES = [
    ("Structured Input", "Collect skills, interests, knowledge level and preferred work type through a simple form."),
    ("Vocabulary NLP", "Normalise the typed vocabulary (case, spaces, aliases such as C++) so equal skills match."),
    ("Vector Projection", "Compare your profile with curated career profiles using TF-IDF vector representations."),
    ("Diagnostic Output", "Recommend the top three careers with skill-gap analysis and practical next steps."),
]
TECHS = ["Python", "Pandas", "NumPy", "Scikit-learn", "TF-IDF", "Cosine Similarity", "Streamlit", "Joblib"]
HIGHLIGHT = {"TF-IDF", "Cosine Similarity"}


def _pipeline(n_careers: int, n_features: int) -> str:
    steps = [("Career profiles", f"{n_careers} careers", False), ("TF-IDF vectors", f"{n_features} features", False),
             ("User profile vector", "Your selected terms", True), ("Cosine similarity", "Angle between vectors", False),
             ("Top 3 careers", "Ranked best fit", True)]
    parts = []
    for index, (name, sub, dark) in enumerate(steps):
        parts.append(f"<div class='pipe-step'><span class='pipe-pill{' dark' if dark else ''}'>{name}</span>"
                     f"<small>{sub}</small></div>")
        if index < len(steps) - 1:
            parts.append("<span class='pipe-arrow'>&rarr;</span>")
    return "<div class='pipe'>" + "".join(parts) + "</div>"


def render_about(pages) -> None:
    careers = get_careers()
    n_careers = len(careers)
    n_features = len(get_recommender().vectorizer.vocabulary_)

    st.markdown(
        "<div class='kicker'>TECHNICAL WHITEPAPER &amp; ARCHITECTURE</div><div class='page-title'>About Project</div>"
        "<div class='page-sub'>Technical documentation, methodology and implementation details."
        "<span class='tag blue'>TF-IDF Engine</span><span class='tag'>University AI Project</span></div>",
        unsafe_allow_html=True)

    left, right = st.columns([1, 1], gap="medium")
    left.markdown(
        "<div class='about-card'><h3>Project overview</h3>"
        "<p class='lead'>A university AI project that helps students discover suitable career paths from "
        "their self-reported skills, knowledge level and interests.</p>"
        "<p>It is a content-based recommender: it compares what you tell us with a curated dataset of career "
        "profiles using Machine Learning vector matching, then explains the skill gaps and what to learn "
        "next.</p><div class='corpus'><b>Curated educational dataset</b><br>"
        f"{n_careers} career profiles written for this project. It is not live job-market data.</div></div>",
        unsafe_allow_html=True)
    cards = "".join(f"<div class='obj'><b>{t}</b><p>{d}</p></div>" for t, d in OBJECTIVES)
    right.markdown(f"<div class='about-card'><div class='obj-head'><h3>Objectives</h3><span class='tag'>4 Pillars"
                   f"</span></div><div class='obj-grid'>{cards}</div></div>", unsafe_allow_html=True)

    chips = "".join(f"<span class='tech{' on' if t in HIGHLIGHT else ''}'>{t}</span>" for t in TECHS)
    st.markdown("<div class='about-card'><div class='obj-head'><h3>Technologies used</h3>"
                f"<small>Core stack &amp; libraries</small></div><div>{chips}</div></div>", unsafe_allow_html=True)

    st.markdown(
        "<div class='about-card'><div class='obj-head'><h3>How the Machine Learning works</h3>"
        "<small>Algorithmic pipeline workflow</small></div>" + _pipeline(n_careers, n_features) +
        "<div class='three-col'>"
        "<div><b>Content-Based Filtering</b><p>Compares the user's declared skills and interests with each "
        "career's profile. No ratings from other users are needed.</p><code>score(u, c) = cos(&theta;)</code></div>"
        "<div><b>TF-IDF Vectorization</b><p>Term Frequency-Inverse Document Frequency gives less weight to terms "
        "that appear in many careers and more weight to terms that identify a role.</p>"
        "<code>tfidf(t,d) = tf(t,d) &times; idf(t)</code></div>"
        "<div><b>Cosine Geometry</b><p>Measures the angle between the user vector and each career vector, so the "
        "length of the profile does not favour long lists of skills.</p>"
        "<code>cos(&theta;) = (A &middot; B) / (||A|| ||B||)</code></div></div></div>", unsafe_allow_html=True)

    st.markdown(
        "<div class='limits'><div class='obj-head'><h3>Model &amp; Scope Limitations</h3>"
        "<span class='tag warn'>Research Prototype Notice</span></div><ul>"
        "<li>Recommendations are suggestions, not guarantees of employment or career success.</li>"
        f"<li>The model uses a small curated educational dataset of {n_careers} careers.</li>"
        "<li>The similarity score shows vocabulary overlap with a career profile, not the probability of "
        "getting a job.</li>"
        "<li>It does not replace academic counselling or advice from career professionals.</li>"
        "<li>Result quality depends on the completeness and honesty of the information you enter.</li></ul></div>",
        unsafe_allow_html=True)

    foot_left, foot_right = st.columns([3, 1], vertical_alignment="center")
    foot_left.markdown(f"<div class='about-foot'>University AI project &nbsp;&bull;&nbsp; "
                       f"Vector space: {n_features} features</div>", unsafe_allow_html=True)
    foot_right.button("Run New Assessment  →", key="about_run", type="tertiary", on_click=go_to,
                      args=("assessment",))
