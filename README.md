# CareerPath AI - Career Recommendation System Using Machine Learning

A university AI project. The user enters skills, interests, knowledge level and preferred
work type; the system recommends the **top 3 matching tech careers**, shows the skill gaps
and suggests what to learn next. Built with Python and Streamlit.

## How the Machine Learning works

This is a **content-based recommender**:

1. Every career in `dataset/careers.csv` becomes a "document" of terms
   (required skills, related interests and work types; skills are weighted x2).
2. `TfidfVectorizer` (scikit-learn) turns each document into a numeric vector. TF-IDF gives
   a higher weight to terms that identify a career and a lower weight to terms found in many careers.
3. The user's profile is converted to a vector with the **same fitted vectorizer**.
4. **Cosine similarity** between the user vector and every career vector gives the match score.
5. The three highest scores are shown. Ties are ordered by career title, so the same input always
   gives the same output.

The fitted vectorizer is saved with `joblib` in `models/` and rebuilt automatically when the
dataset changes or the file is missing/corrupted.

## Screens

Log In, Sign Up, Home, Assessment, Results, AI Chat, About Project, Profile.

- **Accounts:** stored locally in `data/users.json`. Passwords are never saved as text: each one
  is stored as a random salt + PBKDF2-HMAC-SHA256 hash (200,000 iterations).
- **AI Chat:** a **local retrieval assistant**, not a large language model. It matches the question
  to a topic with TF-IDF + cosine similarity and answers from the project dataset and the
  user's own results. It does not use the internet or any external AI service.
- **Assessment history:** each finished assessment is saved in the user's account and can be
  reopened from the Profile screen.

## Dataset

`dataset/careers.csv` contains 18 careers written for this educational project (skills, interests,
technologies, learning topics, work types). It is a **curated educational dataset, not real
job-market data**.

## Run on Windows (VS Code)

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py --server.headless true
```

Then open http://localhost:8501 in the browser.

## Tests

```
python -m pytest -v
```

The tests cover the dataset, preprocessing, the recommendation engine (the four required test
cases, limited/unknown input, ordering and determinism), the saved vectorizer, accounts and
passwords, the profile helpers and the chat assistant.

## Project structure

```
app.py                 navigation only
src/                   data loading, preprocessing, ML engine, accounts, chat assistant
ui/                    one file per screen + theme/CSS
dataset/careers.csv    career data
tests/                 automated tests
models/                saved TF-IDF vectorizer (generated)
data/users.json        local accounts (generated, not committed)
```

## Limitations

- Recommendations are suggestions, **not guarantees** of career success.
- The match score measures vocabulary overlap with a career profile; it is not a probability of
  getting a job.
- The dataset is small (18 careers) and curated; no accuracy figure is claimed.
- Accounts are stored in a local JSON file, which is suitable for a demo, not for production.
- The chat assistant understands English only and answers only about the dataset and the user's results.
