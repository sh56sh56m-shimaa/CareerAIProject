"""Automated tests for the recommendation engine.

Run from the project root with:  python -m pytest -v
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.data_loader import DatasetError, load_careers  # noqa: E402
from src.preprocessing import normalize_term, normalize_terms  # noqa: E402
from src.recommendation_engine import CareerRecommender, UserProfile  # noqa: E402


@pytest.fixture(scope="module")
def recommender(tmp_path_factory):
    model_path = tmp_path_factory.mktemp("models") / "vectorizer.pkl"
    return CareerRecommender(load_careers(), model_path=model_path)


def titles(results):
    return [item["title"] for item in results]


# ----------------------------------------------------------------- dataset
def test_dataset_has_at_least_15_careers():
    assert len(load_careers()) >= 15


def test_missing_dataset_raises_clear_error(tmp_path):
    with pytest.raises(DatasetError):
        load_careers(tmp_path / "does_not_exist.csv")


def test_corrupted_dataset_raises_clear_error(tmp_path):
    bad = tmp_path / "bad.csv"
    bad.write_text("id,title\n1,Only two columns\n", encoding="utf-8")
    with pytest.raises(DatasetError):
        load_careers(bad)


# ----------------------------------------------------------- preprocessing
def test_normalization_handles_special_cases():
    assert normalize_term("  C++ ") == "cpp"
    assert normalize_term("Machine Learning") == "machine_learning"
    assert normalize_term("UI/UX Design") == "ui_ux_design"
    assert normalize_term("") == ""


def test_duplicates_are_removed():
    assert normalize_terms(["Python", "python", " PYTHON ", "SQL"]) == ["python", "sql"]


# ------------------------------------------------ the 4 prompt test cases
def test_web_development_profile(recommender):
    result = recommender.recommend(UserProfile(skills=["HTML", "CSS", "JavaScript", "React"]))
    assert titles(result)[0] in {"Frontend Developer", "Full Stack Developer"}
    assert {"Frontend Developer", "Full Stack Developer"} <= set(titles(result))


def test_data_analysis_profile(recommender):
    result = recommender.recommend(UserProfile(skills=["Python", "SQL", "Excel", "Statistics"]))
    assert titles(result)[0] == "Data Analyst"
    assert "Data Scientist" in titles(result)


def test_ai_profile(recommender):
    result = recommender.recommend(UserProfile(
        skills=["Python", "Machine Learning", "Mathematics", "Data Analysis"]))
    assert {"Machine Learning Engineer", "AI Engineer", "Data Scientist"} == set(titles(result))


def test_cybersecurity_profile(recommender):
    result = recommender.recommend(UserProfile(
        skills=["Networking", "Linux", "Security", "Python"]))
    assert titles(result)[0] == "Cybersecurity Analyst"
    assert "Network Engineer" in titles(result)


# ------------------------------------------------------ limited information
def test_limited_information_is_rejected_not_crashing(recommender):
    profile = UserProfile(skills=["Python"])
    valid, message = recommender.validate_profile(profile)
    assert not valid and message
    with pytest.raises(ValueError):
        recommender.recommend(profile)


def test_empty_profile_is_rejected(recommender):
    valid, _ = recommender.validate_profile(UserProfile())
    assert not valid


def test_unknown_input_is_handled_safely(recommender):
    profile = UserProfile(skills=["Zxqv", "Blorp", "Nonsense"])
    valid, _ = recommender.validate_profile(profile)
    assert not valid


def test_unknown_terms_mixed_with_known_ones_are_ignored(recommender):
    result = recommender.recommend(UserProfile(skills=["HTML", "CSS", "JavaScript", "Zxqv"]))
    assert titles(result)[0] in {"Frontend Developer", "Full Stack Developer"}


# ---------------------------------------------------------- output quality
def test_never_more_than_three_results(recommender):
    result = recommender.recommend(
        UserProfile(skills=["Python", "SQL", "Git"], interests=["Web Development"]), top_n=10)
    assert len(result) <= 3


def test_results_are_sorted_by_score(recommender):
    result = recommender.recommend(UserProfile(skills=["Python", "SQL", "Excel"]))
    scores = [item["score"] for item in result]
    assert scores == sorted(scores, reverse=True)


def test_results_change_when_profile_changes(recommender):
    web = recommender.recommend(UserProfile(skills=["HTML", "CSS", "JavaScript"]))
    sec = recommender.recommend(UserProfile(skills=["Networking", "Linux", "Security"]))
    assert titles(web) != titles(sec)


def test_same_input_gives_same_output(recommender):
    profile = UserProfile(skills=["Python", "SQL", "Git"], interests=["Software Development"])
    assert recommender.recommend(profile) == recommender.recommend(profile)


def test_skill_order_and_case_do_not_matter(recommender):
    a = recommender.recommend(UserProfile(skills=["Python", "SQL", "Excel"]))
    b = recommender.recommend(UserProfile(skills=["excel", "PYTHON", "sql", "sql"]))
    assert a == b


def test_scores_are_valid_percentages(recommender):
    for item in recommender.recommend(UserProfile(skills=["Python", "SQL", "Excel"])):
        assert 0 <= item["score"] <= 100


def test_matching_and_missing_skills_are_consistent(recommender):
    item = recommender.recommend(UserProfile(skills=["Python", "SQL", "Excel"]))[0]
    assert set(item["matching_skills"]) | set(item["missing_skills"]) == set(item["required_skills"])
    assert not set(item["matching_skills"]) & set(item["missing_skills"])


# -------------------------------------------------------- saved vectorizer
def test_vectorizer_is_saved_and_reused(tmp_path):
    path = tmp_path / "v.pkl"
    first = CareerRecommender(load_careers(), model_path=path)
    assert path.exists()
    second = CareerRecommender(load_careers(), model_path=path)
    profile = UserProfile(skills=["Python", "SQL", "Excel"])
    assert first.recommend(profile) == second.recommend(profile)


def test_corrupted_vectorizer_file_is_recovered(tmp_path):
    path = tmp_path / "v.pkl"
    path.write_bytes(b"this is not a pickle")
    rec = CareerRecommender(load_careers(), model_path=path)
    assert rec.recommend(UserProfile(skills=["HTML", "CSS", "JavaScript"]))
