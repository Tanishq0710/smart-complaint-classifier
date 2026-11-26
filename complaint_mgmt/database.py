"""
database.py — SQLite schema, initialisation, and CRUD helpers.
All complaint data and staff accounts are stored locally in complaints.db.
"""

import sqlite3
import uuid
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "complaints.db"


# ── Connection helper ────────────────────────────────────────────────────────

def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")  # Safe for concurrent readers
    return conn


# ── Schema initialisation ────────────────────────────────────────────────────

SCHEMA = """
CREATE TABLE IF NOT EXISTS complaints (
    complaint_id   TEXT PRIMARY KEY,
    customer_name  TEXT NOT NULL,
    contact        TEXT NOT NULL,
    complaint_text TEXT NOT NULL,
    category       TEXT NOT NULL,
    status         TEXT NOT NULL DEFAULT 'Pending',
    urgency_hint   TEXT NOT NULL DEFAULT 'Low',
    sentiment_score REAL NOT NULL DEFAULT 0.0,
    latency_ms     REAL,
    submitted_at   TEXT NOT NULL,
    updated_at     TEXT NOT NULL,
    staff_response TEXT DEFAULT '',
    staff_username TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS staff_users (
    username      TEXT PRIMARY KEY,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'staff'
);
"""


def init_db():
    """Create tables if they don't exist and seed a default admin account."""
    with get_conn() as conn:
        conn.executescript(SCHEMA)
        # Seed default admin if no users exist
        cur = conn.execute("SELECT COUNT(*) FROM staff_users")
        if cur.fetchone()[0] == 0:
            from auth import hash_password
            conn.execute(
                "INSERT INTO staff_users (username, password_hash, role) VALUES (?, ?, ?)",
                ("admin", hash_password("admin123"), "admin"),
            )
            conn.commit()


# ── Complaint CRUD ────────────────────────────────────────────────────────────

def generate_complaint_id() -> str:
    """Return a short, human-readable complaint ID, e.g. CMP-A3F2."""
    short = uuid.uuid4().hex[:6].upper()
    return f"CMP-{short}"


def create_complaint(
    customer_name: str,
    contact: str,
    complaint_text: str,
    category: str,
    urgency_hint: str,
    sentiment_score: float,
    latency_ms: float,
) -> str:
    """Insert a new complaint and return its complaint_id."""
    cid = generate_complaint_id()
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO complaints
               (complaint_id, customer_name, contact, complaint_text,
                category, status, urgency_hint, sentiment_score,
                latency_ms, submitted_at, updated_at, staff_response, staff_username)
               VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?, ?, '', '')""",
            (cid, customer_name, contact, complaint_text,
             category, urgency_hint, sentiment_score,
             latency_ms, now, now),
        )
        conn.commit()
    return cid


def get_complaint(complaint_id: str) -> sqlite3.Row | None:
    """Fetch a single complaint by ID."""
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT * FROM complaints WHERE complaint_id = ?",
            (complaint_id,),
        )
        return cur.fetchone()


def get_all_complaints(category: str = "All", status: str = "All") -> list:
    """Return complaints optionally filtered by category and/or status."""
    sql = "SELECT * FROM complaints WHERE 1=1"
    params: list = []
    if category and category != "All":
        sql += " AND category = ?"
        params.append(category)
    if status and status != "All":
        sql += " AND status = ?"
        params.append(status)
    sql += " ORDER BY submitted_at DESC"
    with get_conn() as conn:
        cur = conn.execute(sql, params)
        return [dict(r) for r in cur.fetchall()]


def count_by_category() -> dict:
    """Return {category: count} for all complaints."""
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT category, COUNT(*) as cnt FROM complaints GROUP BY category"
        )
        return {row["category"]: row["cnt"] for row in cur.fetchall()}


def update_complaint_status(
    complaint_id: str,
    status: str,
    staff_response: str,
    staff_username: str,
):
    """Update the status and staff response for a complaint."""
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    with get_conn() as conn:
        conn.execute(
            """UPDATE complaints
               SET status=?, staff_response=?, staff_username=?, updated_at=?
               WHERE complaint_id=?""",
            (status, staff_response, staff_username, now, complaint_id),
        )
        conn.commit()


# ── Staff user CRUD ───────────────────────────────────────────────────────────

def get_staff_user(username: str) -> sqlite3.Row | None:
    with get_conn() as conn:
        cur = conn.execute(
            "SELECT * FROM staff_users WHERE username = ?", (username,)
        )
        return cur.fetchone()


def list_staff_users() -> list:
    with get_conn() as conn:
        cur = conn.execute("SELECT username, role FROM staff_users ORDER BY username")
        return [dict(r) for r in cur.fetchall()]


def add_staff_user(username: str, password: str, role: str = "staff"):
    from auth import hash_password
    with get_conn() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO staff_users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, hash_password(password), role),
        )
        conn.commit()
