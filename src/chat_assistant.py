"""Local career assistant (NO external AI, no internet, no LLM).

How it works
------------
1. INTENT: the message is compared with example questions for every topic using
   TF-IDF + cosine similarity (the same idea as the recommender). The closest
   topic wins; if nothing is close enough the assistant says it did not understand.
2. CAREER: the career is found by matching its title (or a unique short name such
   as "backend") inside the message; otherwise the user's top result is used.
3. ANSWER: a template is filled with facts from the career dataset and from the
   user's own results. Nothing is generated or invented.
"""

import re
from typing import Dict, List, Optional

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .career_analysis import analyze_skills

MIN_INTENT_SCORE = 0.18

INTENT_EXAMPLES: Dict[str, List[str]] = {
    "greeting": ["hello", "hi", "hey there", "good morning", "good evening", "hi assistant"],
    "thanks": ["thanks", "thank you", "thank you so much", "great thanks", "appreciate it"],
    "help": ["what can you do", "help", "how can you help me", "what can I ask you",
             "what questions can I ask"],
    "describe": ["what does a career do", "what is a data analyst", "tell me about this career",
                 "describe the role", "what is the job about", "explain the career",
                 "what do they do day to day"],
    "skills": ["what skills do I need", "which skills are required for the career",
               "required skills", "what should I know to become", "skills needed for this job",
               "what are the requirements"],
    "technologies": ["which tools should I learn", "what technologies are used", "which technologies to learn",
                     "what tools frameworks does it use", "which libraries do I need", "tech stack"],
    "learn": ["what should I learn", "how do I start", "learning roadmap", "what to study next",
              "give me a study plan", "where do I begin", "next steps to learn"],
    "improve": ["how can I improve my match score", "how do I raise my score",
                "what skills should I prioritize", "which skills am I missing", "my skill gaps",
                "what should I add to my profile", "how to get a better match"],
    "my_results": ["what are my results", "what is my top match", "which career fits me",
                   "my recommendations", "what careers were recommended to me", "show my best match",
                   "summarise my results"],
    "my_profile": ["what skills do I have", "what is in my profile", "my selected skills",
                   "what did I select"],
    "how_works": ["how does the recommender work", "how do you choose careers",
                  "how does this system work", "how are recommendations made", "explain the algorithm"],
    "tfidf": ["what is tf-idf", "explain tfidf", "what does tf idf mean",
              "term frequency inverse document frequency"],
    "cosine": ["what is cosine similarity", "explain cosine similarity", "how is similarity calculated",
               "what does cosine mean"],
    "score_meaning": ["what does the match score mean", "what does 73 percent mean",
                      "is the score a probability", "how accurate is the score", "can I trust the percentage"],
    "list_careers": ["which careers do you cover", "list all careers", "what careers are available",
                     "what jobs are in the dataset", "show all career paths"],
    "out_of_scope": ["salary", "how much money does it pay", "salary range", "resume tips",
                     "cv advice", "interview questions", "job openings", "companies hiring",
                     "which company should I apply to"],
}


OUT_OF_SCOPE_WORDS = re.compile(r"\b(salary|salaries|pay|paid|resume|cv|interview|hiring|vacanc\w*|job openings?)\b", re.I)


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9+#]+", " ", text.lower()).strip()


class CareerChatAssistant:
    """Rule + retrieval based assistant that answers from the local dataset."""

    def __init__(self, careers: pd.DataFrame):
        self.careers = careers.reset_index(drop=True)
        self._labels, examples = [], []
        for intent, phrases in INTENT_EXAMPLES.items():
            for phrase in phrases:
                self._labels.append(intent)
                examples.append(phrase)
        self._vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self._matrix = self._vectorizer.fit_transform(examples)
        self._aliases = self._build_aliases()

    # ------------------------------------------------------------ understanding
    def _build_aliases(self) -> Dict[str, str]:
        """Alias -> career title. Full titles plus short names that are unique."""
        aliases = {}
        for title in self.careers["title"]:
            aliases[_norm(title).replace(" ", "")] = title
        suffixes = (" developer", " engineer", " analyst", " administrator", " designer", " tester")
        counts: Dict[str, int] = {}
        short_names = {}
        for title in self.careers["title"]:
            low = title.lower()
            for suffix in suffixes:
                if low.endswith(suffix):
                    short = _norm(low[: -len(suffix)]).replace(" ", "")
                    if len(short) >= 5:
                        short_names[title] = short
                        counts[short] = counts.get(short, 0) + 1
        for title, short in short_names.items():
            if counts[short] == 1:
                aliases.setdefault(short, title)
        aliases.update({"mlengineer": "Machine Learning Engineer", "uiux": "UI/UX Designer",
                        "dba": "Database Administrator", "qa": "Software Tester"})
        return aliases

    def find_career(self, message: str) -> Optional[str]:
        squashed = _norm(message).replace(" ", "")
        found = [(len(alias), title) for alias, title in self._aliases.items() if alias in squashed]
        return max(found)[1] if found else None

    def detect_intent(self, message: str) -> Optional[str]:
        vector = self._vectorizer.transform([_norm(message)])
        scores = cosine_similarity(vector, self._matrix).ravel()
        best = int(scores.argmax())
        return self._labels[best] if scores[best] >= MIN_INTENT_SCORE else None

    # ------------------------------------------------------------------ answers
    def _row(self, title: str) -> pd.Series:
        return self.careers[self.careers["title"] == title].iloc[0]

    def reply(self, message: str, results: Optional[List[dict]] = None, profile=None) -> str:
        message = (message or "").strip()
        if not message:
            return "Please type a question first."
        title = self.find_career(message)
        if OUT_OF_SCOPE_WORDS.search(message):  # topics the dataset does not contain
            return self._answer_out_of_scope(title, results, profile)
        intent = self.detect_intent(message)
        if intent is None and title:
            intent = "describe"
        if intent is None:
            return ("I did not understand that. I can answer questions about the careers in this project, "
                    "your results, skill gaps and how the recommender works. " + self._try_asking())
        handler = getattr(self, f"_answer_{intent}")
        return handler(title, results, profile)

    def _try_asking(self) -> str:
        return ("Try: *\"What skills do I need for Data Analyst?\"*, *\"How can I improve my match score?\"* "
                "or *\"What is TF-IDF?\"*")

    def _ask_which(self) -> str:
        names = ", ".join(self.careers["title"].head(6)) + ", ..."
        return f"Which career do you mean? For example: {names} Ask again with the career name."

    def _target(self, title, results):
        """The career asked about, or the user's best match when none was named."""
        if title:
            return title
        return results[0]["title"] if results else None

    def _answer_greeting(self, title, results, profile):
        return "Hello! Ask me about a career, your skill gaps, or how the recommendations are made."

    def _answer_thanks(self, title, results, profile):
        return "You are welcome! Ask me anything else about the careers or your results."

    def _answer_help(self, title, results, profile):
        return ("I can: \n- describe a career, its skills, tools and what to learn\n"
                "- explain your results and the skills you should improve\n"
                "- explain TF-IDF, cosine similarity and what the score means\n\n"
                "I answer only from this project's dataset of "
                f"{len(self.careers)} careers. I am a local retrieval assistant, not a large language model.")

    def _answer_describe(self, title, results, profile):
        target = self._target(title, results)
        if not target:
            return self._ask_which()
        row = self._row(target)
        return (f"**{target}**: {row['description']}\n\n"
                f"Typical work types: {', '.join(row['work_types'])}. "
                f"Related interests: {', '.join(row['related_interests'])}.")

    def _answer_skills(self, title, results, profile):
        target = self._target(title, results)
        if not target:
            return self._ask_which()
        row = self._row(target)
        text = f"Required skills for **{target}**: {', '.join(row['required_skills'])}."
        if profile is not None and profile.skills:
            analysis = analyze_skills(profile.skills, row["required_skills"])
            have = ", ".join(analysis["matching_skills"]) or "none yet"
            gap = ", ".join(analysis["missing_skills"]) or "none"
            text += f"\n\nYou already have: {have}.\nStill missing: {gap}."
        return text

    def _answer_technologies(self, title, results, profile):
        target = self._target(title, results)
        if not target:
            return self._ask_which()
        return f"Technologies commonly used as a **{target}**: {', '.join(self._row(target)['technologies'])}."

    def _answer_learn(self, title, results, profile):
        target = self._target(title, results)
        if not target:
            return self._ask_which()
        row = self._row(target)
        topics = "\n".join(f"- {t}" for t in row["learning_topics"])
        return f"A learning path for **{target}**:\n{topics}\n\nTools to practise with: {', '.join(row['technologies'][:3])}."

    def _answer_improve(self, title, results, profile):
        if not results or profile is None:
            return "Complete the Assessment first, then I can tell you which skills would improve your match."
        lines = []
        for item in ([r for r in results if r["title"] == title] or results):
            missing = ", ".join(item["missing_skills"]) or "no missing skills"
            lines.append(f"- **{item['title']}** ({item['score']:.1f}% match): focus on {missing}.")
        return ("Skills to prioritise, based on your last assessment:\n" + "\n".join(lines) +
                "\n\nAdding a skill you really have and re-running the Assessment will update the scores.")

    def _answer_my_results(self, title, results, profile):
        if not results:
            return "You have no results yet. Complete the Assessment first."
        lines = [f"{i}. **{r['title']}**: {r['score']:.1f}% similarity, {r['skill_coverage']:.0f}% skill coverage"
                 for i, r in enumerate(results, 1)]
        return "Your latest recommendations:\n" + "\n".join(lines)

    def _answer_my_profile(self, title, results, profile):
        if profile is None:
            return "I do not have your profile yet. Complete the Assessment first."
        return (f"Skills: {', '.join(profile.skills) or '-'}\n\nInterests: {', '.join(profile.interests) or '-'}\n\n"
                f"Level: {profile.level}. Work types: {', '.join(profile.work_types) or '-'}.")

    def _answer_how_works(self, title, results, profile):
        return ("Every career is turned into a list of terms (skills, interests, work types). TF-IDF converts them "
                "to numbers, your profile is converted the same way, and cosine similarity measures how close "
                "your profile is to each career. The three closest careers are shown.")

    def _answer_tfidf(self, title, results, profile):
        return ("TF-IDF = Term Frequency x Inverse Document Frequency. A term that appears in only a few careers "
                "gets a higher weight than a term that appears in many, so distinctive skills matter more.")

    def _answer_cosine(self, title, results, profile):
        return ("Cosine similarity measures the angle between two vectors: cos(theta) = (A . B) / (||A|| ||B||). "
                "1 means the same direction (a very close match) and 0 means nothing in common.")

    def _answer_score_meaning(self, title, results, profile):
        return ("The score shows how much your selected terms overlap with a career profile in the dataset. "
                "It is NOT a probability of getting a job. Its quality depends on the information you enter.")

    def _answer_list_careers(self, title, results, profile):
        return f"The dataset covers {len(self.careers)} careers: " + ", ".join(self.careers["title"]) + "."

    def _answer_out_of_scope(self, title, results, profile):
        return ("I cannot answer that: this project has no salary, hiring, resume or interview data and does not "
                "use the internet. " + self._try_asking())
