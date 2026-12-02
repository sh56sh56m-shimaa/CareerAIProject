"""Tests for the local account system.  Run: python -m pytest -v"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.auth_storage import (  # noqa: E402
    authenticate, hash_password, password_strength, register_user, verify_password,
)


def test_password_is_never_stored_as_plain_text(tmp_path):
    users_file = tmp_path / "users.json"
    ok, _ = register_user("Sara Ahmed", "sara@example.com", "MyPassw0rd!", "Student", users_file)
    assert ok
    content = users_file.read_text(encoding="utf-8")
    assert "MyPassw0rd!" not in content
    assert "password_hash" in content


def test_same_password_gives_different_hashes():
    assert hash_password("SamePassword1")[1] != hash_password("SamePassword1")[1]


def test_verify_password():
    salt, digest = hash_password("Secret123")
    assert verify_password("Secret123", salt, digest)
    assert not verify_password("secret123", salt, digest)


def test_register_then_login(tmp_path):
    users_file = tmp_path / "users.json"
    register_user("Sara", "Sara@Example.com", "Passw0rd1", "Student", users_file)
    user = authenticate("sara@example.com", "Passw0rd1", users_file)
    assert user and user["full_name"] == "Sara"
    assert "password_hash" not in user and "salt" not in user


def test_wrong_password_or_unknown_email_fails(tmp_path):
    users_file = tmp_path / "users.json"
    register_user("Sara", "sara@example.com", "Passw0rd1", "Student", users_file)
    assert authenticate("sara@example.com", "wrong-password", users_file) is None
    assert authenticate("nobody@example.com", "Passw0rd1", users_file) is None


def test_duplicate_email_is_rejected(tmp_path):
    users_file = tmp_path / "users.json"
    register_user("Sara", "sara@example.com", "Passw0rd1", "Student", users_file)
    ok, message = register_user("Other", "SARA@example.com", "Passw0rd2", "Student", users_file)
    assert not ok and "already registered" in message


def test_validation_messages(tmp_path):
    users_file = tmp_path / "users.json"
    assert not register_user("", "a@b.com", "Passw0rd1", "Student", users_file)[0]
    assert not register_user("Sara", "not-an-email", "Passw0rd1", "Student", users_file)[0]
    assert not register_user("Sara", "a@b.com", "short", "Student", users_file)[0]
    assert not register_user("Sara", "a@b.com", "NoNumbersHere", "Student", users_file)[0]
    assert not register_user("Sara", "a@b.com", "Passw0rd1", "Wizard", users_file)[0]


def test_corrupted_users_file_does_not_crash(tmp_path):
    users_file = tmp_path / "users.json"
    users_file.write_text("{ this is not json", encoding="utf-8")
    assert authenticate("a@b.com", "x", users_file) is None
    ok, _ = register_user("Sara", "a@b.com", "Passw0rd1", "Student", users_file)
    assert not ok


def test_password_strength_levels():
    assert password_strength("abc")[0] == 0
    assert password_strength("Passw0rd!")[0] == 4
    assert json.dumps(password_strength("Passw0rd1"))
