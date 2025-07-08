# core/advice.py
"""
Very‑lightweight study‑tip generator.

• If you later want GPT advice, just replace the rule‑based branch
  with an OpenAI call (remember to keep the same function signature).
"""

import random

GENERIC_TIPS = [
    "Revise core concepts and practise sample problems.",
    "Create concise summary notes after each study session.",
    "Teach the topic to a friend to expose gaps in understanding.",
    "Solve previous‑year question papers under timed conditions.",
    "Use spaced‑repetition flashcards for key formulas/definitions.",
]

SUBJECT_TIPS = {
    "Mathematics": [
        "Focus on proof techniques and derivations, not just final answers.",
        "Re‑derive each formula from first principles at least once.",
    ],
    "Programming": [
        "Rewrite existing code from memory to cement syntax patterns.",
        "Debug small snippets to sharpen error‑tracing skills.",
    ],
    "Network": [
        "Draw packet‑flow diagrams to visualise protocols.",
    ],
    # … add any subject keywords you like
}

def generate_study_tip(subject_name: str, grade: str) -> str:
    """
    Returns a **one‑sentence** actionable study tip.
    – If grade is already excellent, returns a ‘keep up’ tip.
    – Otherwise chooses a subject‑specific or generic growth tip.
    """
    if grade in ("O", "A+"):
        return "Keep up the momentum by tackling advanced problems and mentoring peers."
    # keyword match
    for keyword, tips in SUBJECT_TIPS.items():
        if keyword.lower() in subject_name.lower():
            return random.choice(tips)
    # default fallback
    return random.choice(GENERIC_TIPS)
