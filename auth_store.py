from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time

import bcrypt


DEFAULT_USERS_DB = Path(__file__).resolve().with_name("users.db")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72
MAX_FAILED_ATTEMPTS = 5
LOCKOUT_SECONDS = 300
DEMO_SESSION_LIMIT = 20
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DUMMY_PASSWORD_HASH = bcrypt.hashpw(secrets.token_bytes(32), bcrypt.gensalt())


class AuthValidationError(ValueError):
    pass


class DuplicateEmailError(AuthValidationError):
    pass


@dataclass(frozen=True)
class LoginResult:
    status: str
    full_name: str | None = None
    retry_after_seconds: int = 0


def resolve_entry(page: str | None, auth_mode: str | None) -> str:
    if page == "landing":
        return "landing"
    if auth_mode in {"account", "demo"}:
        return "interview"
    if page == "demo":
        return "demo"
    if page == "signup":
        return "signup"
    return "login"


def normalize_email(email: str) -> str:
    return email.strip().casefold()


class AuthStore:
    def __init__(self, db_path: Path | str = DEFAULT_USERS_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def _connection(self):
        connection = sqlite3.connect(self.db_path, timeout=10)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS login_attempts (
                    email TEXT PRIMARY KEY,
                    failures INTEGER NOT NULL,
                    locked_until REAL NOT NULL DEFAULT 0
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS demo_usage (
                    usage_date TEXT PRIMARY KEY,
                    session_count INTEGER NOT NULL
                )
                """
            )
        if os.name == "posix":
            self.db_path.chmod(0o600)

    def create_account(
        self,
        full_name: str,
        email: str,
        password: str,
        confirm_password: str,
    ) -> None:
        name = full_name.strip()
        normalized_email = normalize_email(email)
        if not name:
            raise AuthValidationError("Enter your full name.")
        if len(name) > 120:
            raise AuthValidationError("Full name must be 120 characters or fewer.")
        if (
            len(normalized_email) > 254
            or not EMAIL_PATTERN.fullmatch(normalized_email)
        ):
            raise AuthValidationError("Enter a valid email address.")
        if len(password) < MIN_PASSWORD_LENGTH:
            raise AuthValidationError("Password must be at least 8 characters.")
        if len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise AuthValidationError(
                "Password must be no more than 72 bytes when encoded."
            )
        if password != confirm_password:
            raise AuthValidationError("Passwords do not match.")

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("ascii")
        created_at = datetime.now(timezone.utc).isoformat()
        try:
            with self._connection() as connection:
                connection.execute(
                    """
                    INSERT INTO users (email, full_name, password_hash, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (normalized_email, name, password_hash, created_at),
                )
        except sqlite3.IntegrityError:
            raise DuplicateEmailError(
                "An account with that email already exists."
            ) from None

    def authenticate(self, email: str, password: str, now: float | None = None) -> LoginResult:
        normalized_email = normalize_email(email)
        current_time = time.time() if now is None else now
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            attempt = connection.execute(
                "SELECT failures, locked_until FROM login_attempts WHERE email = ?",
                (normalized_email,),
            ).fetchone()
            if attempt and attempt["locked_until"] > current_time:
                return LoginResult(
                    "locked",
                    retry_after_seconds=max(
                        1, int(attempt["locked_until"] - current_time + 0.999)
                    ),
                )
            if attempt and attempt["locked_until"]:
                connection.execute(
                    "DELETE FROM login_attempts WHERE email = ?",
                    (normalized_email,),
                )
                attempt = None

            account = connection.execute(
                "SELECT full_name, password_hash FROM users WHERE email = ?",
                (normalized_email,),
            ).fetchone()
            candidate_hash = (
                account["password_hash"].encode("ascii")
                if account
                else DUMMY_PASSWORD_HASH
            )
            try:
                password_matches = bcrypt.checkpw(
                    password.encode("utf-8"), candidate_hash
                )
            except ValueError:
                password_matches = False

            if account and password_matches:
                connection.execute(
                    "DELETE FROM login_attempts WHERE email = ?",
                    (normalized_email,),
                )
                return LoginResult("authenticated", full_name=account["full_name"])

            failures = attempt["failures"] + 1 if attempt else 1
            locked_until = (
                current_time + LOCKOUT_SECONDS
                if failures >= MAX_FAILED_ATTEMPTS
                else 0
            )
            connection.execute(
                """
                INSERT INTO login_attempts (email, failures, locked_until)
                VALUES (?, ?, ?)
                ON CONFLICT(email) DO UPDATE SET
                    failures = excluded.failures,
                    locked_until = excluded.locked_until
                """,
                (normalized_email, failures, locked_until),
            )
            if locked_until:
                return LoginResult(
                    "locked",
                    retry_after_seconds=LOCKOUT_SECONDS,
                )
            return LoginResult("invalid")

    def consume_demo_slot(
        self,
        limit: int = DEMO_SESSION_LIMIT,
        now: datetime | None = None,
    ) -> bool:
        if limit <= 0:
            return False
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None:
            current = current.replace(tzinfo=timezone.utc)
        usage_date = current.astimezone(timezone.utc).date().isoformat()
        with self._connection() as connection:
            connection.execute("BEGIN IMMEDIATE")
            usage = connection.execute(
                "SELECT session_count FROM demo_usage WHERE usage_date = ?",
                (usage_date,),
            ).fetchone()
            session_count = usage["session_count"] if usage else 0
            if session_count >= limit:
                return False
            connection.execute(
                """
                INSERT INTO demo_usage (usage_date, session_count)
                VALUES (?, 1)
                ON CONFLICT(usage_date) DO UPDATE SET
                    session_count = excluded.session_count + demo_usage.session_count
                """,
                (usage_date,),
            )
            return True
