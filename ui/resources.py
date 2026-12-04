"""Cached data and model objects shared by all screens."""

import streamlit as st

from src.data_loader import load_careers
from src.recommendation_engine import CareerRecommender


@st.cache_data(show_spinner=False)
def get_careers():
    """Career dataset (read once, then cached)."""
    return load_careers()


@st.cache_resource(show_spinner=False)
def get_recommender() -> CareerRecommender:
    """TF-IDF model, fitted (or loaded from models/) once per server session."""
    return CareerRecommender(get_careers())
