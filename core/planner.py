# core/planner.py
"""
7‑Day Smart Study‑Planner
─────────────────────────
• EXACTLY two subjects per day – always at least one “weak” subject.
• Adds a (topic, tip) pair and — if enabled — YouTube videos (≤ 2 each).
• Persists the plan to *pending_tasks.json* so the same student
  sees the same plan every login on the same day.
• Public helpers used by the GUI:
    generate_weekly_plan, load_saved_plan,
    notify_pending_tasks, mark_task_completed
"""

import json, os, random
from datetime import datetime
from pathlib import Path
from tkinter import messagebox
from config.constants import YOUTUBE_API_ENABLED
from utils.youtube      import fetch_youtube_links        # safe wrapper

_PLAN_FILE = "pending_tasks.json"        # simple per‑device cache

# ── topic / tip banks ─────────────────────────────────────────────
TOPIC_TIPS = {   # ←‑‑ (unchanged – shortened here for brevity)
    "Java Programming": [
        ("OOP Concepts",          "Revise interfaces and abstraction; code one mini‑example."),
        ("Collections Framework", "Draw a mind‑map of List, Set, Queue; practise two API calls.")
    ],
    # … (add the rest of your subjects exactly as before)
}

GENERIC_TIPS = [
    "Use active recall and spaced repetition while revising.",
    "Teach the topic aloud to check your understanding."
]

def _topic_tip(subject: str):
    bank = TOPIC_TIPS.get(subject, [])
    if bank:
        return random.choice(bank)
    return ("Self‑study Session", random.choice(GENERIC_TIPS))

# ═════════════════════════════════════════════════════════════════
def generate_weekly_plan(subject_rows: list[dict]) -> dict:
    """Return {day: [ task, task ]}  ― persists to JSON."""
    if not subject_rows:
        return {}

    # sort weak‑to‑strong by GPA
    weak_sorted = sorted(subject_rows, key=lambda s: s["gpa_weight"])
    weak_pool   = [s["subject"] for s in weak_sorted[:max(1, len(subject_rows)//2)]]
    strong_pool = [s["subject"] for s in subject_rows if s["subject"] not in weak_pool]

    plan: dict[int, list] = {}

    for day in range(1, 8):
        # choose subjects
        weak_subj = random.choice(weak_pool)
        second    = random.choice(strong_pool or weak_pool)
        if second == weak_subj and len(strong_pool) > 1:
            second = random.choice([s for s in strong_pool if s != weak_subj])

        tasks = []
        for subj in (weak_subj, second):
            topic, tip = _topic_tip(subj)
            videos = fetch_youtube_links(f"{subj} {topic}") if YOUTUBE_API_ENABLED else []
            tasks.append({
                "subject": subj,
                "topic":   topic,
                "tip":     tip,
                "videos":  videos,
                "done":    False
            })
        plan[day] = tasks

    _save(plan)
    return plan

# ── persistence helpers ──────────────────────────────────────────
def _save(plan: dict):
    Path(_PLAN_FILE).write_text(json.dumps({
        "date": datetime.now().strftime("%Y‑%m-%d"),
        "plan": plan
    }, indent=2))

def load_saved_plan() -> dict | None:
    """Return prior plan *for today* or None."""
    if not os.path.exists(_PLAN_FILE):
        return None
    try:
        blob = json.loads(Path(_PLAN_FILE).read_text())
        if blob.get("date") == datetime.now().strftime("%Y‑%m-%d"):
            return blob.get("plan")
    except Exception:
        pass
    return None

# ── user‑facing helpers ─────────────────────────────────────────
def notify_pending_tasks():
    plan = load_saved_plan()
    if not plan:
        return
    outstanding = [f"Day {d}" for d,tasks in plan.items()
                   if not all(t["done"] for t in tasks)]
    if outstanding:
        messagebox.showinfo("Pending Tasks",
                            "You still have tasks for: " + ", ".join(outstanding))

def mark_task_completed(day: int):
    plan = load_saved_plan()
    if not plan or day not in plan:
        return
    for t in plan[day]:
        t["done"] = True
    _save(plan)
