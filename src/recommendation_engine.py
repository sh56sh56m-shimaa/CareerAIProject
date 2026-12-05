"""Content-based recommendation engine: TF-IDF + Cosine Similarity.

Workflow
--------
1. Every career becomes a "document" of tokens (skills, interests, work types).
2. TfidfVectorizer turns each document into a numeric vector (fit ONCE).
3. The user's profile is turned into a document the same way and transformed
   with the SAME fitted vectorizer.
4. Cosine similarity between the user vector and every career vector gives
   the match score. The top 3 are returned.
"""

import hashlib
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .career_analysis import analyze_skills, build_learning_direction, build_next_steps
from .data_loader import PROJECT_ROOT
from .preprocessing import build_profile_tokens, normalize_terms, tokenize

logger = logging.getLogger(__name__)

DEFAULT_MODEL_PATH = PROJECT_ROOT / "models" / "tfidf_vectorizer.pkl"
MIN_SELECTIONS = 3      # skills + interests needed before we recommend
TOP_N = 3


@dataclass
class UserProfile:
    """Everything the user tells us in the assessment form."""
    skills: List[str] = field(default_factory=list)
    interests: List[str] = field(default_factory=list)
    level: str = "Beginner"
    work_types: List[str] = field(default_factory=list)


def career_to_document(row: pd.Series) -> str:
    """Turn one career row into the token document used for TF-IDF."""
    tokens = build_profile_tokens(row["required_skills"], row["related_interests"],
                                  row["work_types"])
    return " ".join(tokens)


def _dataset_signature(documents: List[str]) -> str:
    """Hash of the career documents, used to detect an outdated saved vectorizer."""
    return hashlib.md5("\n".join(documents).encode("utf-8")).hexdigest()


class CareerRecommender:
    """Fits (or loads) the TF-IDF vectorizer and produces recommendations."""

    def __init__(self, careers: pd.DataFrame, model_path: Optional[Path] = DEFAULT_MODEL_PATH):
        if careers is None or careers.empty:
            raise ValueError("Career dataset is empty.")
        self.careers = careers.reset_index(drop=True)
        self.model_path = Path(model_path) if model_path else None
        self.documents = [career_to_document(row) for _, row in self.careers.iterrows()]
        self.vectorizer = self._load_or_fit_vectorizer()
        # Career vectors are computed with the same fitted vectorizer.
        self.career_matrix = self.vectorizer.transform(self.documents)

    # ------------------------------------------------------------------ model
    def _new_vectorizer(self) -> TfidfVectorizer:
        return TfidfVectorizer(analyzer=tokenize, sublinear_tf=True)

    def _load_or_fit_vectorizer(self) -> TfidfVectorizer:
        """Reuse the saved vectorizer when it matches the dataset, otherwise refit."""
        signature = _dataset_signature(self.documents)
        if self.model_path and self.model_path.exists():
            try:
                saved = joblib.load(self.model_path)
                if saved.get("signature") == signature:
                    return saved["vectorizer"]
                logger.info("Saved vectorizer is outdated - refitting.")
            except Exception as exc:  # corrupted / incompatible pickle
                logger.warning("Could not load saved vectorizer (%s) - refitting.", exc)
        vectorizer = self._new_vectorizer().fit(self.documents)
        if self.model_path:
            try:
                self.model_path.parent.mkdir(parents=True, exist_ok=True)
                joblib.dump({"vectorizer": vectorizer, "signature": signature}, self.model_path)
            except OSError as exc:
                logger.warning("Could not save vectorizer: %s", exc)
        return vectorizer

    # ------------------------------------------------------------- validation
    def validate_profile(self, profile: UserProfile) -> Tuple[bool, str]:
        """Check the user gave enough (and recognisable) information."""
        skills = normalize_terms(profile.skills)
        interests = normalize_terms(profile.interests)
        if len(skills) + len(interests) < MIN_SELECTIONS:
            return False, (f"Please select at least {MIN_SELECTIONS} items in total "
                           "(skills and interests) so we can find a meaningful match.")
        vocabulary = set(self.vectorizer.vocabulary_)
        if not any(token in vocabulary for token in skills + interests):
            return False, "None of your entries are recognised. Please choose from the lists."
        return True, ""

    # --------------------------------------------------------- recommendation
    def recommend(self, profile: UserProfile, top_n: int = TOP_N) -> List[Dict]:
        """Return up to `top_n` careers (never more than 3 by default), best first."""
        valid, message = self.validate_profile(profile)
        if not valid:
            raise ValueError(message)

        tokens = build_profile_tokens(profile.skills, profile.interests, profile.work_types)
        user_vector = self.vectorizer.transform([" ".join(tokens)])
        scores = cosine_similarity(user_vector, self.career_matrix).ravel()

        # Sort by score (high -> low); equal scores are ordered by title for consistency.
        order = sorted(range(len(scores)),
                       key=lambda i: (-round(float(scores[i]), 6), self.careers.loc[i, "title"]))
        results = []
        for index in order[:min(top_n, TOP_N)]:
            row = self.careers.loc[index]
            analysis = analyze_skills(profile.skills, row["required_skills"])
            results.append({
                "id": row["id"],
                "title": row["title"],
                "score": round(float(scores[index]) * 100, 2),
                "description": row["description"],
                "required_skills": row["required_skills"],
                "matching_skills": analysis["matching_skills"],
                "missing_skills": analysis["missing_skills"],
                "skill_coverage": analysis["skill_coverage"],
                "technologies": row["technologies"],
                "learning_topics": row["learning_topics"],
                "learning_direction": build_learning_direction(
                    row["title"], profile.level, analysis["missing_skills"], row["learning_topics"]),
                "next_steps": build_next_steps(
                    profile.level, analysis["missing_skills"], row["technologies"],
                    row["learning_topics"]),
            })
        return results

    def top_terms(self, career_title: str, n: int = 5) -> List[str]:
        """Highest-weighted TF-IDF terms of a career (handy for explaining the model)."""
        matches = self.careers.index[self.careers["title"] == career_title]
        if len(matches) == 0:
            return []
        weights = self.career_matrix[matches[0]].toarray().ravel()
        names = np.array(self.vectorizer.get_feature_names_out())
        return [names[i] for i in weights.argsort()[::-1][:n] if weights[i] > 0]
