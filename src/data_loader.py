"""Loading and validating the curated career dataset."""

from pathlib import Path
from typing import List

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET_PATH = PROJECT_ROOT / "dataset" / "careers.csv"

REQUIRED_COLUMNS = [
    "id", "title", "description", "required_skills",
    "related_interests", "technologies", "learning_topics", "work_types",
]
LIST_COLUMNS = [
    "required_skills", "related_interests", "technologies",
    "learning_topics", "work_types",
]


class DatasetError(Exception):
    """Raised when the dataset file is missing, empty or corrupted."""


def _split_list(value) -> List[str]:
    """'A;B; C' -> ['A', 'B', 'C']"""
    if pd.isna(value):
        return []
    return [item.strip() for item in str(value).split(";") if item.strip()]


def load_careers(path=DEFAULT_DATASET_PATH) -> pd.DataFrame:
    """Read careers.csv and return a clean DataFrame.

    List-like columns (separated by ';' in the CSV) become Python lists.
    Raises DatasetError with a readable message on any problem.
    """
    path = Path(path)
    if not path.exists():
        raise DatasetError(f"Dataset file not found: {path}")
    try:
        df = pd.read_csv(path, encoding="utf-8")
    except pd.errors.EmptyDataError as exc:
        raise DatasetError("Dataset file is empty.") from exc
    except (pd.errors.ParserError, UnicodeDecodeError) as exc:
        raise DatasetError(f"Dataset file is corrupted: {exc}") from exc

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise DatasetError(f"Dataset is missing required columns: {', '.join(missing)}")
    if df.empty:
        raise DatasetError("Dataset contains no careers.")
    if df["id"].duplicated().any():
        raise DatasetError("Dataset contains duplicated career IDs.")

    df = df[REQUIRED_COLUMNS].copy()
    df["title"] = df["title"].astype(str).str.strip()
    df["description"] = df["description"].fillna("").astype(str).str.strip()
    for column in LIST_COLUMNS:
        df[column] = df[column].apply(_split_list)

    if (df["required_skills"].apply(len) == 0).any():
        raise DatasetError("Every career must have at least one required skill.")
    return df.reset_index(drop=True)


def get_unique_options(careers: pd.DataFrame, column: str) -> List[str]:
    """All distinct values of a list column, sorted case-insensitively.

    Used to fill the multi-select boxes so the UI always matches the dataset.
    """
    values = {item for items in careers[column] for item in items}
    return sorted(values, key=str.lower)
