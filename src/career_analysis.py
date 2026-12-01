"""Skill-gap analysis for a recommended career.

This module does NOT compute the ML score. It only compares the user's skills
with a career's required skills to explain the recommendation:
  * which required skills the user already has,
  * which ones are missing,
  * what the user could learn next.
"""

from typing import Dict, Iterable, List

from .preprocessing import normalize_term, normalize_terms

LEVEL_ADVICE = {
    "Beginner": "Start with the fundamentals and finish one small guided project before moving on.",
    "Intermediate": "Build 2-3 portfolio projects that combine your current skills with the missing ones.",
    "Advanced": "Specialise: contribute to open-source or build a larger real-world project and document it.",
}


def analyze_skills(user_skills: Iterable[str], required_skills: List[str]) -> Dict:
    """Compare user skills with the career's required skills.

    Matching is done on normalised tokens, so "machine learning" and
    "Machine Learning" count as the same skill. Display names come from
    the career's own list.
    """
    user_tokens = set(normalize_terms(user_skills))
    matching = [s for s in required_skills if normalize_term(s) in user_tokens]
    missing = [s for s in required_skills if normalize_term(s) not in user_tokens]
    total = len(required_skills)
    coverage = round(100 * len(matching) / total, 1) if total else 0.0
    return {"matching_skills": matching, "missing_skills": missing, "skill_coverage": coverage}


def build_learning_direction(career_title: str, level: str, missing_skills: List[str],
                             learning_topics: List[str]) -> str:
    """Create a short, readable learning direction for one career."""
    level_text = LEVEL_ADVICE.get(level, LEVEL_ADVICE["Beginner"])
    if missing_skills:
        focus = ", ".join(missing_skills[:3])
        first = f"Focus first on: {focus}."
    else:
        first = "You already cover the listed skills, so deepen them with real projects."
    topic = learning_topics[0] if learning_topics else "core concepts"
    return f"{first} Then study '{topic}'. {level_text}"


def build_next_steps(level: str, missing_skills: List[str], technologies: List[str],
                     learning_topics: List[str]) -> List[str]:
    """Return up to 4 concrete next steps for the results card."""
    steps: List[str] = []
    if missing_skills:
        steps.append(f"Learn the missing skills: {', '.join(missing_skills[:3])}.")
    else:
        steps.append("Strengthen the skills you already have with practice projects.")
    if technologies:
        steps.append(f"Try hands-on with: {', '.join(technologies[:3])}.")
    if learning_topics:
        steps.append(f"Study: {', '.join(learning_topics[:2])}.")
    steps.append(LEVEL_ADVICE.get(level, LEVEL_ADVICE["Beginner"]))
    return steps[:4]