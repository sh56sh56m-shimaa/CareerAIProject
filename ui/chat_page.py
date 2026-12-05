"""AI Chat screen (design from the Stitch mock-up).

The assistant is a LOCAL retrieval assistant (src/chat_assistant.py): TF-IDF
intent matching + answers filled from the dataset and the user's own results.
It is not a large language model and it does not use the internet.
"""

from datetime import datetime
from html import escape

import streamlit as st

from .resources import get_careers
from .state import go_to
from src.chat_assistant import CareerChatAssistant


@st.cache_resource(show_spinner=False)
def get_assistant() -> CareerChatAssistant:
    return CareerChatAssistant(get_careers())


def _now() -> str:
    return datetime.now().strftime("%I:%M %p").lstrip("0")


def _greeting() -> str:
    user, results = st.session_state["user"], st.session_state.get("results")
    first = user["full_name"].split()[0]
    if results:
        second = f", followed by **{results[1]['title']}** ({results[1]['score']:.1f}%)" if len(results) > 1 else ""
        return (f"Hello {first}! Your latest assessment ranks **{results[0]['title']}** "
                f"({results[0]['score']:.1f}%) as your best match{second}.\n\n"
                "Ask me about skill gaps, what to learn next, or how the recommendations are made.")
    return (f"Hello {first}! Complete the **Assessment** first so I can talk about your own results. "
            "Meanwhile you can ask me about any of the careers in the dataset.")


def _ensure_started() -> None:
    if not st.session_state.get("chat"):
        st.session_state["chat"] = [{"role": "assistant", "text": _greeting(), "time": _now()}]


def _ask(question: str) -> None:
    question = (question or "").strip()
    if not question:
        return
    answer = get_assistant().reply(question, st.session_state.get("results"), st.session_state.get("profile"))
    _ensure_started()
    st.session_state["chat"] += [{"role": "user", "text": question, "time": _now()},
                                 {"role": "assistant", "text": answer, "time": _now()}]


def _submit_typed() -> None:
    _ask(st.session_state.get("chat_input", ""))


def _clear() -> None:
    st.session_state["chat"] = []


def _export_text() -> str:
    name = st.session_state["user"]["full_name"]
    lines = ["CareerPath AI - chat transcript", ""]
    for message in st.session_state.get("chat", []):
        who = name if message["role"] == "user" else "CareerPath Assistant"
        lines.append(f"[{message['time']}] {who}: {message['text']}")
    return "\n".join(lines)


def _context_panel() -> None:
    user, results, profile = st.session_state["user"], st.session_state.get("results"), st.session_state.get("profile")
    initials = "".join(p[0] for p in user["full_name"].split()[:2]).upper()
    level = f" &bull; {escape(profile.level)}" if profile else ""
    head = ("<div class='ctx-card'><div class='obj-head'><h3>Active Profile Context</h3>"
            "<span class='tag'>Your data</span></div>"
            f"<div class='ctx-user'><div class='avatar'>{initials}</div><div><b>{escape(user['full_name'])}</b>"
            f"<small>{escape(user['role'])}{level}</small></div></div>")
    if results and profile:
        top = results[0]
        others = " &bull; ".join(f"{escape(r['title'])} ({r['score']:.1f}%)" for r in results[1:])
        chips = "".join(f"<span class='rc ok'>{escape(s)}</span>" for s in profile.skills)
        body = (f"<div class='ctx-top'><div class='obj-head'><small>Top Career Match</small><b class='fit'>"
                f"{top['score']:.1f}% Fit</b></div><div class='ctx-title'>{escape(top['title'])}</div>"
                f"<div class='bar'><i class='cov' style='width:{min(top['score'], 100)}%'></i></div>"
                f"<small>Also: {others}</small></div><div class='mini'>SKILLS YOU SELECTED</div>{chips}")
    else:
        body = ("<div class='ctx-top'><small>No results yet. Complete the Assessment so the assistant "
                "can use your profile.</small></div>")
    st.markdown(head + body + "</div>", unsafe_allow_html=True)
    if not results:
        st.button("Go to Assessment", key="chat_to_assess", on_click=go_to, args=("assessment",))


def render_chat(pages) -> None:
    _ensure_started()
    results = st.session_state.get("results")
    top_title = results[0]["title"] if results else "Data Analyst"

    with st.container(key="chat_head"):
        left, clear, export = st.columns([4, 0.9, 1.4], vertical_alignment="center")
        left.markdown("<div class='page-title' style='font-size:2.1rem'>AI Career Guidance Chat</div>"
                      "<span class='tag blue' style='margin:0'>CareerPath Assistant &bull; Local TF-IDF "
                      "retrieval (not an LLM)</span><div class='page-sub' style='margin-top:.6rem'>Ask about "
                      "role requirements, skills, learning paths or how your match scores are calculated."
                      "</div>", unsafe_allow_html=True)
        clear.button("Clear", key="chat_clear", on_click=_clear, icon=":material/delete_sweep:", width="stretch")
        export.download_button("Export Chat", _export_text(), file_name="career_chat.txt", width="stretch",
                               icon=":material/download:")

    main, side = st.columns([2.1, 1], gap="medium")
    with main:
        with st.container(key="chat_main"):
            if results:
                st.markdown("<div class='session-pill'>Profile loaded from your latest assessment</div>",
                            unsafe_allow_html=True)
            with st.container(height=470, key="chat_box", border=False):
                for message in st.session_state["chat"]:
                    if message["role"] == "assistant":
                        with st.chat_message("assistant", avatar=":material/psychology:"):
                            st.caption(f"CareerPath Assistant · {message['time']}")
                            st.markdown(message["text"])
                    else:
                        with st.chat_message("user"):
                            st.caption(f"{st.session_state['user']['full_name']} · {message['time']}")
                            st.markdown(message["text"].replace("<", "&lt;"))
            suggestions = [f"What skills do I need for {top_title}?", "How can I improve my match score?",
                           "What is TF-IDF?"]
            columns = st.columns(len(suggestions))
            for index, (column, text) in enumerate(zip(columns, suggestions)):
                column.button(text, key=f"chat_sug_{index}", on_click=_ask, args=(text,), width="stretch")
            st.chat_input("Ask CareerPath AI about careers, skills or your results...", key="chat_input",
                          on_submit=_submit_typed)
    with side:
        _context_panel()
        topics = [("Skill Gaps", "How can I improve my match score?"),
                  ("Learning Roadmap", f"What should I learn for {top_title}?"),
                  ("How It Works", "How does the recommender work?")]
        with st.container(key="chat_topics"):
            st.markdown("<h3 style='margin:0 0 .6rem'>Suggested Topics</h3>", unsafe_allow_html=True)
            for index, (label, question) in enumerate(topics):
                st.button(f"{label}: {question}", key=f"chat_topic_{index}", on_click=_ask, args=(question,),
                          width="stretch")
        st.markdown("<div class='ctx-note'>Answers come from the project dataset and your own results. "
                    "Recommendations are suggestions, not guarantees.</div>", unsafe_allow_html=True)
