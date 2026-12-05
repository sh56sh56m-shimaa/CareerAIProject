"""Text normalisation helpers.

Every skill / interest / work-type is converted into ONE clean token
(e.g. "Machine Learning" -> "machine_learning", "C++" -> "cpp").
Using whole phrases as tokens keeps the TF-IDF features meaningful and easy
to explain: one feature == one skill.
"""

import re
from typing import Iterable, List

# Special spellings that would be destroyed by a generic clean-up.
_SPECIAL_TOKENS = {
    "c++": "cpp",
    "c#": "csharp",
    "node.js": "nodejs",
    "ci/cd": "ci_cd",
    "ui/ux design": "ui_ux_design",
    "ui/ux": "ui_ux_design",
}

# A few common alternative spellings typed by users.
_ALIASES = {
    "js": "javascript",
    "ml": "machine_learning",
    "ai": "artificial_intelligence",
    "dl": "deep_learning",
    "nlp": "natural_language_processing",
    "reactjs": "react",
    "react_js": "react",
    "node": "nodejs",
    "ux": "ui_ux_design",
    "ui": "ui_ux_design",
}

WORK_TYPE_PREFIX = "work_"


def normalize_term(term: str) -> str:
    """Convert one skill/interest string into a single normalised token.

    Returns an empty string when nothing useful is left.
    """
    if not isinstance(term, str):
        return ""
    cleaned = term.strip().lower()
    if not cleaned:
        return ""
    if cleaned in _SPECIAL_TOKENS:
        return _SPECIAL_TOKENS[cleaned]
    # Replace every group of non letters/digits with a single underscore.
    token = re.sub(r"[^a-z0-9]+", "_", cleaned).strip("_")
    return _ALIASES.get(token, token)


def normalize_terms(terms: Iterable[str]) -> List[str]:
    """Normalise a list of terms, dropping empties and duplicates.

    The original order is preserved so results stay deterministic.
    """
    seen = set()
    result: List[str] = []
    for term in terms or []:
        token = normalize_term(term)
        if token and token not in seen:
            seen.add(token)
            result.append(token)
    return result


def work_type_token(work_type: str) -> str:
    """Work types get a prefix so 'Design' (work) differs from 'Design' (interest)."""
    token = normalize_term(work_type)
    return f"{WORK_TYPE_PREFIX}{token}" if token else ""


def build_profile_tokens(skills: Iterable[str], interests: Iterable[str],
                         work_types: Iterable[str], skill_weight: int = 2) -> List[str]:
    """Combine skills, interests and work types into one token list.

    Skills are repeated `skill_weight` times because they are the strongest
    signal of a career match. Interests and work types appear once.
    """
    tokens: List[str] = []
    for skill in normalize_terms(skills):
        tokens.extend([skill] * skill_weight)
    tokens.extend(normalize_terms(interests))
    for work_type in work_types or []:
        token = work_type_token(work_type)
        if token and token not in tokens:
            tokens.append(token)
    return tokens


def tokenize(document: str) -> List[str]:
    """Analyzer used by TfidfVectorizer: documents are already space-separated tokens.

    Defined at module level (not a lambda) so the fitted vectorizer can be saved
    with joblib.
    """
    return document.split()
