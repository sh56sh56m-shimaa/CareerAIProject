"""Tests for the local chat assistant.  Run: python -m pytest -v"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.chat_assistant import CareerChatAssistant  # noqa: E402
from src.data_loader import load_careers  # noqa: E402
from src.recommendation_engine import CareerRecommender, UserProfile  # noqa: E402


@pytest.fixture(scope="module")
def bot():
    return CareerChatAssistant(load_careers())


@pytest.fixture(scope="module")
def context(tmp_path_factory):
    profile = UserProfile(skills=["Python", "SQL", "Excel", "Statistics"])
    rec = CareerRecommender(load_careers(), model_path=tmp_path_factory.mktemp("m") / "v.pkl")
    return rec.recommend(profile), profile


def test_skills_question_uses_dataset(bot):
    answer = bot.reply("What skills do I need to become a Data Analyst?")
    assert "Data Analyst" in answer and "SQL" in answer


def test_short_career_name_is_found(bot):
    assert bot.find_career("tell me about backend") == "Backend Developer"
    assert bot.find_career("what does a front-end developer do") == "Frontend Developer"


def test_technologies_and_learning(bot):
    assert "React" in bot.reply("Which technologies should I learn as a Frontend Developer?")
    assert "-" in bot.reply("Give me a learning roadmap for Cloud Engineer")


def test_profile_aware_answers(bot, context):
    results, profile = context
    assert "Data Analyst" in bot.reply("What are my results?", results, profile)
    assert "focus on" in bot.reply("How can I improve my match score?", results, profile)
    assert "Python" in bot.reply("what skills do I have", results, profile)


def test_improve_without_assessment_is_safe(bot):
    assert "Assessment" in bot.reply("How can I improve my match score?")


def test_concept_questions(bot):
    assert "Inverse Document Frequency" in bot.reply("What is TF-IDF?")
    assert "angle" in bot.reply("Explain cosine similarity")
    assert "NOT a probability" in bot.reply("Is the score a probability?")


def test_out_of_scope_is_declined_honestly(bot):
    assert "cannot answer" in bot.reply("What is the salary of a Data Scientist?")


def test_nonsense_and_empty_do_not_crash(bot):
    assert "did not understand" in bot.reply("zzzz qqqq blorp")
    assert bot.reply("   ")
