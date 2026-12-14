import os
from pathlib import Path
import sqlite3

_local_db = Path(__file__).with_name("healthreach.db")
_default_db = Path("/tmp/healthreach.db") if os.environ.get("VERCEL") else _local_db
DB_PATH = Path(os.environ.get("SQLITE_PATH", str(_default_db)))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS pending_accounts (
                username TEXT PRIMARY KEY,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                salt TEXT NOT NULL,
                password_hash TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                username TEXT NOT NULL REFERENCES users(username) ON DELETE CASCADE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS password_otps (
                email TEXT PRIMARY KEY,
                code TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def email_exists(email: str) -> bool:
    email = email.strip().lower()
    with get_connection() as conn:
        in_users = conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone()
        in_pending = conn.execute("SELECT 1 FROM pending_accounts WHERE email = ?", (email,)).fetchone()
        return bool(in_users or in_pending)


def username_exists(username: str) -> bool:
    username = username.strip().lower()
    with get_connection() as conn:
        in_users = conn.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone()
        in_pending = conn.execute("SELECT 1 FROM pending_accounts WHERE username = ?", (username,)).fetchone()
        return bool(in_users or in_pending)


def save_pending_account(
    username: str,
    first_name: str,
    last_name: str,
    email: str,
    salt: str,
    password_hash: str,
) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO pending_accounts
                (username, first_name, last_name, email, salt, password_hash)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (username.lower(), first_name, last_name, email.lower(), salt, password_hash),
        )


def list_confirmable_usernames(preferred: str = "") -> list[str]:
    names: list[str] = []
    if preferred.strip():
        names.append(preferred.strip().lower())
    with get_connection() as conn:
        pending_rows = conn.execute("SELECT username FROM pending_accounts").fetchall()
        user_rows = conn.execute("SELECT username FROM users").fetchall()
    for row in pending_rows + user_rows:
        u = row["username"]
        if u not in names:
            names.append(u)
    return names


def get_account_for_confirmation(username: str) -> dict | None:
    username = username.strip().lower()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM pending_accounts WHERE username = ?", (username,)).fetchone()
        if row:
            return dict(row)
        row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return dict(row) if row else None


def finalize_account(username: str) -> None:
    username = username.strip().lower()
    with get_connection() as conn:
        pending = conn.execute(
            "SELECT * FROM pending_accounts WHERE username = ?", (username,)
        ).fetchone()
        if pending:
            conn.execute(
                """
                INSERT OR REPLACE INTO users
                    (username, first_name, last_name, email, salt, password_hash)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    pending["username"],
                    pending["first_name"],
                    pending["last_name"],
                    pending["email"],
                    pending["salt"],
                    pending["password_hash"],
                ),
            )
            conn.execute("DELETE FROM pending_accounts WHERE username = ?", (username,))


def get_user_by_email(email: str) -> dict | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
        return dict(row) if row else None


def create_session(token: str, username: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO sessions (token, username) VALUES (?, ?)",
            (token, username.strip().lower()),
        )


def save_otp(email: str, code: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO password_otps (email, code) VALUES (?, ?)",
            (email.strip().lower(), code),
        )


def get_otp(email: str) -> str | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT code FROM password_otps WHERE email = ?", (email.strip().lower(),)
        ).fetchone()
        return row["code"] if row else None


def delete_otp(email: str) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM password_otps WHERE email = ?", (email.strip().lower(),))


def update_password_by_email(email: str, salt: str, password_hash: str) -> bool:
    email = email.strip().lower()
    with get_connection() as conn:
        cur = conn.execute(
            "UPDATE users SET salt = ?, password_hash = ? WHERE email = ?",
            (salt, password_hash, email),
        )
        return cur.rowcount > 0