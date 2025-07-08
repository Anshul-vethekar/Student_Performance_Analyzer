# db/db.py  ────────────────────────────────────────────────────────────────
"""
SQLite helper layer
• users
• results
• study_plans       (NEW ‑ stores the 7‑day planner JSON per user & semester)
"""
import sqlite3, hashlib, json
from config.constants import DB_NAME

# ───────── General connection helper ─────────────────────────────────────
def connect_db():
    return sqlite3.connect(DB_NAME)

# ───────── Table creation ────────────────────────────────────────────────
def create_tables():
    conn = connect_db()
    cur  = conn.cursor()

    # USERS ---------------------------------------------------------------
    cur.execute("""
      CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username  TEXT UNIQUE,
        password  TEXT,
        semester  TEXT,
        email     TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
      );
    """)

    # RESULTS -------------------------------------------------------------
    cur.execute("""
      CREATE TABLE IF NOT EXISTS results(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id  INTEGER,
        semester TEXT,
        subject  TEXT,
        theory   INTEGER,
        internal INTEGER,
        practical INTEGER,
        manual    INTEGER,
        credits   INTEGER,
        total     INTEGER,
        grade     TEXT,
        gpa_weight REAL,
        uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
      );
    """)

    # STUDY PLANS  (new) --------------------------------------------------
    cur.execute("""
      CREATE TABLE IF NOT EXISTS study_plans(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id  INTEGER,
        semester TEXT,
        day      INTEGER,        -- 1‑7
        tasks_json TEXT,         -- JSON list for that day
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id)
      );
    """)

    conn.commit()
    conn.close()

# ───────── Password helpers ──────────────────────────────────────────────
def hash_password(raw_pw: str) -> str:
    import hashlib
    return hashlib.sha256(raw_pw.encode()).hexdigest()

# ───────── User CRUD ─────────────────────────────────────────────────────
def register_user(username:str, raw_pw:str, semester:str, email:str=""):
    hashed = hash_password(raw_pw)
    conn,cur = connect_db(), None
    try:
        cur = conn.cursor()
        cur.execute("INSERT INTO users(username,password,semester,email) VALUES (?,?,?,?)",
                    (username, hashed, semester, email))
        conn.commit(); return True, "Registration successful!"
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        if conn: conn.close()

def check_login(username:str, raw_pw:str):
    hashed = hash_password(raw_pw)
    conn = connect_db(); cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=? AND password=?",
                (username, hashed))
    row = cur.fetchone(); conn.close()
    return row

# ───────── Results CRUD ─────────────────────────────────────────────────
def save_result(user_id, subjects, semester):
    conn,cur = connect_db(), connect_db().cursor()
    cur.execute("DELETE FROM results WHERE user_id=? AND semester=?",(user_id, semester))
    for s in subjects:
        cur.execute("""
          INSERT INTO results(user_id,semester,subject,theory,internal,practical,
                              manual,credits,total,grade,gpa_weight)
          VALUES (?,?,?,?,?,?,?,?,?,?,?)
        """, (user_id, semester, s["subject"], s["theory"], 0,
              s["practical"], 0, s["credits"], s["total"],
              s["grade"], s["gpa_weight"]))
    conn.commit(); conn.close()

def fetch_results(user_id):
    conn = connect_db(); cur = conn.cursor()
    cur.execute("""
       SELECT semester, subject, theory, internal, practical, manual,
              credits, total, grade, gpa_weight
       FROM results WHERE user_id=?
       ORDER BY uploaded_at DESC
    """, (user_id,))
    rows = cur.fetchall(); conn.close(); return rows

# ───────── Study‑Planner helpers (NEW) ───────────────────────────────────
def save_study_plan(user_id:int, semester:str, plan:dict):
    """
    plan = { 1:[{subject,topic,tips,videos},…], 2:[…], … }
    Clears previous plan for this semester & user, then inserts 7 days.
    """
    conn, cur = connect_db(), connect_db().cursor()
    cur.execute("DELETE FROM study_plans WHERE user_id=? AND semester=?",
                (user_id, semester))
    for day, tasks in plan.items():               # day = 1…7
        cur.execute("""
          INSERT INTO study_plans(user_id, semester, day, tasks_json)
          VALUES (?,?,?,?)
        """, (user_id, semester, day, json.dumps(tasks)))
    conn.commit(); conn.close()

def load_study_plan(user_id:int, semester:str) -> dict:
    """
    Returns {} if no saved plan, else {1:[…],2:[…],…}
    """
    conn = connect_db(); cur = conn.cursor()
    cur.execute("""
      SELECT day, tasks_json FROM study_plans
      WHERE user_id=? AND semester=?
      ORDER BY day
    """, (user_id, semester))
    rows = cur.fetchall(); conn.close()
    return {day: json.loads(blob) for day, blob in rows} if rows else {}

# ────────── Study‑Planner helpers ──────────
import json
def save_study_plan(user_id:int, semester:str, plan:dict):
    conn = connect_db(); cur = conn.cursor()
    cur.execute("DELETE FROM study_plans WHERE user_id=? AND semester=?",
                (user_id, semester))
    for day, tasks in plan.items():
        cur.execute(
            "INSERT INTO study_plans(user_id, semester, day, tasks_json) VALUES (?,?,?,?)",
            (user_id, semester, day, json.dumps(tasks))
        )
    conn.commit(); conn.close()

def load_study_plan(user_id:int, semester:str):
    conn = connect_db(); cur = conn.cursor()
    cur.execute("SELECT day, tasks_json FROM study_plans WHERE user_id=? AND semester=? ORDER BY day",
                (user_id, semester))
    rows = cur.fetchall(); conn.close()
    return {day: json.loads(blob) for day, blob in rows} if rows else {}
