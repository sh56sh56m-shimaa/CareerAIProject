"""Results screen (design from the Stitch mock-up).

Everything shown comes from the recommendation engine's output for the
profile saved by the Assessment screen. Nothing here is invented.
"""

from datetime import date
from html import escape

import streamlit as st

from .state import go_to


def _chips(items, css) -> str:
    return "".join(f"<span class='rc {css}'>{escape(str(i))}</span>" for i in items) or \
        "<span class='sel-empty'>None</span>"


def _score(item) -> str:
    return (f"<div class='score'><b>{item['score']:.1f}%</b><small>MATCH</small>"
            "<div>SIMILARITY SCORE</div></div>")


def _have_box(item) -> str:
    have, total = len(item["matching_skills"]), len(item["required_skills"])
    return (f"<div class='rbox have'><div class='rbox-h'><span>SKILLS YOU HAVE ({item['skill_coverage']:.0f}%)</span>"
            f"<b>{have} / {total}</b></div>{_chips(item['matching_skills'], 'ok')}</div>")


def _gap_box(item) -> str:
    n = len(item["missing_skills"])
    return (f"<div class='rbox gap'><div class='rbox-h'><span>SKILLS TO IMPROVE</span>"
            f"<b>{n} missing</b></div>{_chips(item['missing_skills'], 'warn')}</div>")


def _tech_box(item) -> str:
    return ("<div class='rbox tech'><div class='rbox-h'><span>TECHNOLOGIES TO LEARN</span></div>"
            f"{_chips(item['technologies'][:3], 'plain')}</div>")


def _best_card(item) -> None:
    steps = "".join(f"<li>{escape(s)}</li>" for s in item["next_steps"])
    left, right = st.columns([1.35, 1], gap="medium")
    with st.container(key="res_best"):
        st.markdown(
            f"<div class='res-top'><div><span class='rank on'>#1</span><span class='res-title'>"
            f"{escape(item['title'])}</span><span class='best'>BEST MATCH</span></div>{_score(item)}</div>"
            f"<p class='res-desc'>{escape(item['description'])}</p>", unsafe_allow_html=True)
        left, right = st.columns([1.35, 1], gap="medium")
        left.markdown(
            "<div class='mini'>REQUIRED SKILLS</div>" + _chips(item["required_skills"], "plain")
            + f"<div class='two'>{_have_box(item)}{_gap_box(item)}</div>"
            "<div class='mini'>TECHNOLOGIES TO LEARN</div>" + _chips(item["technologies"], "plain"),
            unsafe_allow_html=True)
        right.markdown(f"<div class='next-card'><h4>Suggested Next Steps</h4><ul>{steps}</ul></div>",
                       unsafe_allow_html=True)


def _small_card(rank, item) -> None:
    steps = "".join(f"<li>{escape(s)}</li>" for s in item["next_steps"][:3])
    with st.container(key=f"res_{rank}"):
        st.markdown(
            f"<div class='res-top'><div><span class='rank'>#{rank}</span><span class='res-title'>"
            f"{escape(item['title'])}</span></div>{_score(item)}</div>"
            f"<p class='res-desc'>{escape(item['description'])}</p>"
            f"<div class='three'>{_have_box(item)}{_gap_box(item)}{_tech_box(item)}</div>"
            f"<div class='next-line'><b>NEXT STEPS</b><ul>{steps}</ul></div>", unsafe_allow_html=True)


def _comparison(results) -> None:
    rows = "".join(
        f"<div class='cmp'><div class='cmp-h'><b>{escape(r['title'])}</b><span>Sim: {r['score']:.1f}% "
        f"<em>Cov: {r['skill_coverage']:.1f}%</em></span></div>"
        f"<div class='bar'><i class='sim' style='width:{min(r['score'], 100)}%'></i></div>"
        f"<div class='bar'><i class='cov' style='width:{min(r['skill_coverage'], 100)}%'></i></div></div>"
        for r in results)
    st.markdown(
        "<div class='cmp-head'><div><h3>Score Comparison</h3><p>Vector cosine similarity compared with "
        "explicit skill coverage.</p></div><div class='legend'><span><i class='sim'></i>Similarity Score (%)</span>"
        f"<span><i class='cov'></i>Skill Coverage (%)</span></div></div>{rows}"
        "<div class='cmp-note'>Similarity score shows how close your profile is to the career profile in "
        "the TF-IDF vector space. It is <b>NOT</b> a guaranteed probability of career success or job market "
        "qualification.</div>", unsafe_allow_html=True)


def _report_text(profile, results) -> str:
    lines = ["CareerPath AI - Career Recommendation Report", f"Date: {date.today().isoformat()}",
             f"Level: {profile.level}", f"Skills: {', '.join(profile.skills) or '-'}",
             f"Interests: {', '.join(profile.interests) or '-'}",
             f"Work types: {', '.join(profile.work_types) or '-'}", ""]
    for number, item in enumerate(results, 1):
        lines += [f"#{number} {item['title']} - similarity {item['score']:.1f}%, "
                  f"skill coverage {item['skill_coverage']:.1f}%",
                  f"  You have: {', '.join(item['matching_skills']) or '-'}",
                  f"  To improve: {', '.join(item['missing_skills']) or '-'}",
                  f"  Technologies: {', '.join(item['technologies'])}", "  Next steps:"]
        lines += [f"   - {s}" for s in item["next_steps"]] + [""]
    lines.append("Recommendations are suggestions, not guarantees of career success.")
    return "\n".join(lines)


def _roadmap(results) -> None:
    blocks = "".join(
        f"<div class='road'><h4>{escape(r['title'])}</h4><p>{escape(r['learning_direction'])}</p>"
        f"<div class='mini'>TOPICS TO STUDY</div>{_chips(r['learning_topics'], 'plain')}</div>"
        for r in results)
    st.markdown(f"<div class='mini'>CUSTOM LEARNING ROADMAP</div>{blocks}", unsafe_allow_html=True)


def render_results(pages) -> None:
    results, profile = st.session_state.get("results"), st.session_state.get("profile")
    if not results or profile is None:
        st.markdown("<div class='page-title'>Your Career Recommendations</div>"
                    "<div class='page-sub'>You have no results yet. Complete the assessment first.</div>",
                    unsafe_allow_html=True)
        st.button("Go to Assessment", key="res_empty", type="primary", on_click=go_to, args=("assessment",))
        return

    head, export = st.columns([3.2, 1], vertical_alignment="center")
    head.markdown("<span class='hero-badge'>ALGORITHMIC SYNTHESIS</span>"
                  "<div class='page-title'>Your Career Recommendations</div>"
                  "<div class='page-sub'>Based on TF-IDF vectorization and cosine similarity matching with "
                  "your selected profile.</div>", unsafe_allow_html=True)
    with export:
        st.download_button("Export Report", _report_text(profile, results), file_name="career_report.txt",
                           icon=":material/download:", width="stretch")

    _best_card(results[0])
    for rank, item in enumerate(results[1:], 2):
        _small_card(rank, item)
    with st.container(key="res_compare"):
        _comparison(results)
        left, right = st.columns([1, 1], vertical_alignment="center")
        left.button("Try Again / Adjust Profile", key="res_again", on_click=go_to, args=("assessment",),
                    icon=":material/refresh:")
        road = right.toggle("Show Custom Learning Roadmap", key="res_road")
        if road:
            _roadmap(results)
