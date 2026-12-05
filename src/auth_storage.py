"""Local user accounts with salted + hashed passwords (no database needed).

Accounts are stored in data/users.json. A password is NEVER saved as text:
we save a random salt and a PBKDF2-SHA256 hash of (password + salt).
At login we hash the typed password with the saved salt and compare results.
"""

import hashlib
import hmac
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional, Tuple

from .data_loader import PROJECT_ROOT

DEFAULT_USERS_PATH = PROJECT_ROOT / "data" / "users.json"
PBKDF2_ITERATIONS = 200_000
MIN_PASSWORD_LENGTH = 8
ROLES = ["Student", "Fresh Graduate", "Career Switcher"]
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthError(Exception):
    """Raised when the users file is unreadable."""


# ------------------------------------------------------------------ passwords
def hash_password(password: str, salt: Optional[bytes] = None) -> Tuple[str, str]:
    """Return (salt_hex, hash_hex). A new random salt is made when none is given."""
    salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return salt.hex(), digest.hex()


def verify_password(password: str, salt_hex: str, hash_hex: str) -> bool:
    """Check a typed password against the stored salt + hash."""
    try:
        _, candidate = hash_password(password, bytes.fromhex(salt_hex))
    except ValueError:
        return False
    return hmac.compare_digest(candidate, hash_hex)  # constant-time comparison


def password_strength(password: str) -> Tuple[int, str]:
    """Score 0-4 (for the strength bar) and a label."""
    score = 0
    if len(password) >= MIN_PASSWORD_LENGTH:
        score += 1
    if re.search(r"[a-z]", password) and re.search(r"[A-Z]", password):
        score += 1
    if re.search(r"\d", password):
        score += 1
    if re.search(r"[^A-Za-z0-9]", password):
        score += 1
    labels = ["Too weak", "Weak", "Fair", "Good", "Strong"]
    return score, labels[score]


# -------------------------------------------------------------------- storage
def normalize_email(email: str) -> str:
    return (email or "").strip().lower()


def _load_users(path: Path) -> Dict[str, dict]:
    path = Path(path)
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, OSError) as exc:
        raise AuthError(f"The users file is unreadable: {exc}") from exc
    if not isinstance(data, dict):
        raise AuthError("The users file has an invalid format.")
    return data


def _save_users(users: Dict[str, dict], path: Path) -> None:
    """Write safely: save to a temp file first, then replace the real one."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, temp_name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as file:
            json.dump(users, file, indent=2, ensure_ascii=False)
        os.replace(temp_name, path)
    except OSError:
        if os.path.exists(temp_name):
            os.remove(temp_name)
        raise


def _public_user(record: dict) -> dict:
    """User data that is safe to keep in the session (no password info)."""
    return {key: value for key, value in record.items() if key not in ("salt", "password_hash")}


# ------------------------------------------------------------------ main API
def register_user(full_name: str, email: str, password: str, role: str,
                  path: Path = DEFAULT_USERS_PATH) -> Tuple[bool, str]:
    """Create an account. Returns (success, message)."""
    full_name = (full_name or "").strip()
    email = normalize_email(email)
    if not full_name:
        return False, "Please enter your full name."
    if not EMAIL_PATTERN.match(email):
        return False, "Please enter a valid email address."
    if len(password or "") < MIN_PASSWORD_LENGTH or not re.search(r"\d", password):
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters and include a number."
    if role not in ROLES:
        return False, "Please choose a valid role."

    try:
        users = _load_users(path)
    except AuthError as exc:
        return False, str(exc)
    if email in users:
        return False, "This email is already registered."

    salt_hex, hash_hex = hash_password(password)
    users[email] = {
        "full_name": full_name,
        "email": email,
        "role": role,
        "salt": salt_hex,
        "password_hash": hash_hex,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    try:
        _save_users(users, path)
    except OSError as exc:
        return False, f"Could not save the account: {exc}"
    return True, "Account created successfully."


def authenticate(email: str, password: str, path: Path = DEFAULT_USERS_PATH) -> Optional[dict]:
    """Return the user (without password data) if the login is correct, else None."""
    email = normalize_email(email)
    try:
        users = _load_users(path)
    except AuthError:
        return None
    record = users.get(email)
    if record and verify_password(password or "", record.get("salt", ""), record.get("password_hash", "")):
        return _public_user(record)
    return None


# ------------------------------------------------------- profile / history helpers
MAX_HISTORY = 20


def _json_safe(value):
    """Convert numpy numbers / odd types so the data can be saved as JSON."""
    return json.loads(json.dumps(value, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def update_user_profile(email: str, full_name: str, role: str,
                        path: Path = DEFAULT_USERS_PATH) -> Tuple[bool, str]:
    """Change the name and role of an existing account."""
    full_name = (full_name or "").strip()
    if not full_name:
        return False, "Please enter your full name."
    if role not in ROLES:
        return False, "Please choose a valid role."
    email = normalize_email(email)
    try:
        users = _load_users(path)
    except AuthError as exc:
        return False, str(exc)
    if email not in users:
        return False, "Account not found."
    users[email]["full_name"], users[email]["role"] = full_name, role
    try:
        _save_users(users, path)
    except OSError as exc:
        return False, f"Could not save your changes: {exc}"
    return True, "Profile updated."


def change_password(email: str, current_password: str, new_password: str,
                    path: Path = DEFAULT_USERS_PATH) -> Tuple[bool, str]:
    """Replace the password after checking the current one."""
    email = normalize_email(email)
    try:
        users = _load_users(path)
    except AuthError as exc:
        return False, str(exc)
    record = users.get(email)
    if not record or not verify_password(current_password or "", record.get("salt", ""),
                                         record.get("password_hash", "")):
        return False, "Current password is incorrect."
    if len(new_password or "") < MIN_PASSWORD_LENGTH or not re.search(r"\d", new_password):
        return False, f"New password must be at least {MIN_PASSWORD_LENGTH} characters and include a number."
    record["salt"], record["password_hash"] = hash_password(new_password)
    try:
        _save_users(users, path)
    except OSError as exc:
        return False, f"Could not save your new password: {exc}"
    return True, "Password updated."


def add_assessment(email: str, profile: dict, results: list,
                   path: Path = DEFAULT_USERS_PATH) -> Optional[list]:
    """Save one finished assessment in the user's history. Returns the new history (or None)."""
    email = normalize_email(email)
    try:
        users = _load_users(path)
    except AuthError:
        return None
    record = users.get(email)
    if record is None:
        return None
    history = record.get("assessment_history")
    history = history if isinstance(history, list) else []
    history.append({"completed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "profile": _json_safe(profile), "results": _json_safe(results)})
    record["assessment_history"] = history[-MAX_HISTORY:]
    try:
        _save_users(users, path)
    except OSError:
        return None
    return record["assessment_history"]
