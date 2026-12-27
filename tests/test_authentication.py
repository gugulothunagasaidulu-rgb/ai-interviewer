from datetime import datetime, timezone
from pathlib import Path
import sqlite3

import bcrypt
from streamlit.testing.v1 import AppTest

from auth_store import (
    AuthStore,
    AuthValidationError,
    DEMO_SESSION_LIMIT,
    DuplicateEmailError,
    resolve_entry,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_signup_stores_a_bcrypt_hash_in_a_temporary_database(tmp_path):
    store = AuthStore(tmp_path / "users.db")
    password = "correct-horse"

    store.create_account("A Student", "Student@example.com", password, password)

    with sqlite3.connect(store.db_path) as connection:
        stored_hash = connection.execute(
            "SELECT password_hash FROM users WHERE email = ?",
            ("student@example.com",),
        ).fetchone()[0]
    assert stored_hash != password
    assert bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("ascii"))


def test_signup_rejects_duplicate_email_regardless_of_capitalization(tmp_path):
    store = AuthStore(tmp_path / "users.db")
    store.create_account("A Student", "Student@example.com", "correct-horse", "correct-horse")

    try:
        store.create_account(
            "Another Student",
            "STUDENT@EXAMPLE.COM",
            "another-password",
            "another-password",
        )
    except DuplicateEmailError:
        pass
    else:
        raise AssertionError("Expected duplicate email to be rejected")


def test_signup_validates_email_password_length_and_confirmation(tmp_path):
    store = AuthStore(tmp_path / "users.db")
    invalid_signups = [
        ("Student", "not-an-email", "correct-horse", "correct-horse"),
        ("Student", "student@example.com", "short", "short"),
        ("Student", "student@example.com", "correct-horse", "different-password"),
    ]
    for signup in invalid_signups:
        try:
            store.create_account(*signup)
        except AuthValidationError:
            continue
        raise AssertionError("Expected invalid signup data to be rejected")


def test_login_accepts_correct_credentials_and_masks_both_login_errors(tmp_path):
    store = AuthStore(tmp_path / "users.db")
    store.create_account("A Student", "Student@example.com", "correct-horse", "correct-horse")

    correct = store.authenticate("STUDENT@example.com", "correct-horse")
    wrong_password = store.authenticate("student@example.com", "incorrect-password")
    wrong_email = store.authenticate("missing@example.com", "correct-horse")

    assert correct.status == "authenticated"
    assert correct.full_name == "A Student"
    assert wrong_password.status == wrong_email.status == "invalid"


def test_login_locks_after_five_failures_and_resets_after_the_pause(tmp_path):
    store = AuthStore(tmp_path / "users.db")
    store.create_account("A Student", "student@example.com", "correct-horse", "correct-horse")

    results = [
        store.authenticate("student@example.com", "wrong-password", now=100)
        for _ in range(5)
    ]
    assert results[-1].status == "locked"
    assert results[-1].retry_after_seconds == 300
    assert store.authenticate(
        "student@example.com", "correct-horse", now=101
    ).status == "locked"
    assert store.authenticate(
        "student@example.com", "correct-horse", now=400
    ).status == "authenticated"


def test_unrecognized_query_parameters_cannot_bypass_login():
    for page in ("app", "interview", "account", "admin", None):
        assert resolve_entry(page, None) == "login"
    assert resolve_entry("signup", None) == "signup"
    assert resolve_entry("demo", None) == "demo"
    assert resolve_entry("signup", "account") == "interview"
    assert resolve_entry("demo", "demo") == "interview"


def test_demo_entry_is_one_click_and_limited_per_utc_day(tmp_path):
    store = AuthStore(tmp_path / "users.db")
    first_day = datetime(2026, 12, 26, tzinfo=timezone.utc)

    assert resolve_entry("demo", None) == "demo"
    assert store.consume_demo_slot(limit=DEMO_SESSION_LIMIT, now=first_day)
    assert store.consume_demo_slot(limit=1, now=first_day) is False
    assert store.consume_demo_slot(
        limit=1, now=datetime(2026, 12, 27, tzinfo=timezone.utc)
    )


def test_entry_runs_existing_streamlit_app_with_session_state_and_page_config(
    monkeypatch,
    tmp_path,
):
    monkeypatch.setenv("AI_INTERVIEW_USERS_DB", str(tmp_path / "users.db"))
    app_test = AppTest.from_file(str(PROJECT_ROOT / "app.py"))
    app_test.session_state["_auth_mode"] = "account"
    app_test.session_state["_auth_user_name"] = "A Student"
    app_test.session_state["_auth_page"] = "login"
    app_test.session_state["auth_probe"] = "preserved"

    app_test.run()

    assert not app_test.exception
    assert app_test.session_state["screen"] == "details"
    assert app_test.session_state["auth_probe"] == "preserved"


def test_landing_login_button_switches_to_login_in_session_state(monkeypatch, tmp_path):
    monkeypatch.setenv("AI_INTERVIEW_USERS_DB", str(tmp_path / "users.db"))
    app_test = AppTest.from_file(str(PROJECT_ROOT / "app.py"))

    app_test.run()
    app_test.button(key="landing_login").click().run()

    assert not app_test.exception
    assert app_test.session_state["_auth_page"] == "login"
    assert any(element.value == "Log in" for element in app_test.title)
