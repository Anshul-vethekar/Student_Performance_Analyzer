# db/db.py  ────────────────────────────────────────────────────────────────
"""
SQLite helper layer
• users
• results           (keyed per‑user)
• study_plans       (7‑day planner, keyed per‑user)
"""
# pylint: disable=invalid-name
import os, sqlite3, hashlib, json
from config.constants import DB_NAME

# ───────── General connection helper ─────────────────────────────────────
### >>> PATCH: make row results easier to read
def connect_db():
    """
    Returns a *row‑factory* connection so we can access cols by name:
        row["username"] instead of row[1]
    """
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn
### <<< PATCH


# ───────── Table creation ────────────────────────────────────────────────
def create_tables():
    conn = connect_db()
    cur  = conn.cursor()

    # USERS ---------------------------------------------------------------
    cur.execute("""
      CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username   TEXT UNIQUE,
        password   TEXT,
        semester   TEXT,                -- default sem on signup
        email      TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
      );
    """)

    # RESULTS -------------------------------------------------------------
    cur.execute("""
      CREATE TABLE IF NOT EXISTS results(
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER,
        semester    TEXT,
        subject     TEXT,
        theory      INTEGER,
        internal    INTEGER,
        practical   INTEGER,
        manual      INTEGER,
        credits     INTEGER,
        total       INTEGER,
        grade       TEXT,
        gpa_weight  REAL,
        uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
      );
    """)

    # STUDY PLANS ---------------------------------------------------------
    cur.execute("""
      CREATE TABLE IF NOT EXISTS study_plans(
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id     INTEGER,
        semester    TEXT,
        day         INTEGER,        -- 1‑7
        tasks_json  TEXT,           -- JSON list for that day
        created_at  TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
      );
    """)

    conn.commit()
    conn.close()


# ───────── Password helpers ──────────────────────────────────────────────
def hash_password(raw_pw: str) -> str:
    return hashlib.sha256(raw_pw.encode()).hexdigest()


# ───────── User CRUD ─────────────────────────────────────────────────────
def register_user(username: str, raw_pw: str, semester: str, email: str = ""):
    hashed = hash_password(raw_pw)
    conn   = connect_db()
    try:
        conn.execute(
            "INSERT INTO users(username, password, semester, email) "
            "VALUES (?,?,?,?)",
            (username, hashed, semester, email),
        )
        conn.commit()
        return True, "Registration successful!"
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        conn.close()


def check_login(username: str, raw_pw: str):
    hashed = hash_password(raw_pw)
    conn   = connect_db()
    row    = conn.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, hashed),
    ).fetchone()
    conn.close()
    return row


# ───────── Results CRUD ─────────────────────────────────────────────────
### >>> PATCH: single connection, user‑scoped upsert
def save_result(user_id: int, subjects: list[dict], semester: str):
    """
    Replaces ALL rows for this user & semester with fresh ones from parser.
    Each element of *subjects* is the dict produced by pdf parser.
    """
    conn = connect_db()
    cur  = conn.cursor()

    cur.execute("DELETE FROM results WHERE user_id=? AND semester=?",
                (user_id, semester))

    for s in subjects:
        cur.execute(
            """
            INSERT INTO results(
                user_id, semester, subject,
                theory, internal, practical, manual,
                credits, total, grade, gpa_weight
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                user_id, semester, s["subject"],
                s["theory"], s.get("internal", 0),
                s["practical"], s.get("manual", 0),
                s["credits"], s["total"],
                s["grade"], s["gpa_weight"],
            ),
        )

    conn.commit()
    conn.close()
### <<< PATCH


def fetch_results(user_id: int):
    conn = connect_db()
    rows = conn.execute(
        """
        SELECT semester, subject, theory, internal, practical, manual,
               credits, total, grade, gpa_weight
        FROM results
        WHERE user_id=?
        ORDER BY uploaded_at DESC
        """,
        (user_id,),
    ).fetchall()
    conn.close()
    return rows


### >>> PATCH: sometimes GUI needs only latest semester
def fetch_results_by_semester(user_id: int, semester: str):
    conn = connect_db()
    rows = conn.execute(
        """
        SELECT subject, theory, internal, practical, manual,
               credits, total, grade, gpa_weight
        FROM results
        WHERE user_id=? AND semester=?
        """,
        (user_id, semester),
    ).fetchall()
    conn.close()
    return rows
### <<< PATCH


# ───────── Study‑Planner helpers ────────────────────────────────────────
def save_study_plan(user_id: int, semester: str, plan: dict):
    """
    plan = { 1:[{subject,topic,tips,videos}, …], … }
    """
    conn = connect_db()
    cur  = conn.cursor()

    cur.execute("DELETE FROM study_plans WHERE user_id=? AND semester=?",
                (user_id, semester))

    for day, tasks in plan.items():         # day = 1…7
        cur.execute(
            """
            INSERT INTO study_plans(user_id, semester, day, tasks_json)
            VALUES (?,?,?,?)
            """,
            (user_id, semester, day, json.dumps(tasks)),
        )

    conn.commit()
    conn.close()


def load_study_plan(user_id: int, semester: str) -> dict:
    conn = connect_db()
    rows = conn.execute(
        """
        SELECT day, tasks_json
        FROM study_plans
        WHERE user_id=? AND semester=?
        ORDER BY day
        """,
        (user_id, semester),
    ).fetchall()
    conn.close()
    return {row["day"]: json.loads(row["tasks_json"]) for row in rows} if rows else {}
