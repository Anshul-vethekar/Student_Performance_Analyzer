# ── Application constants & API keys ──────────────────────────────
DB_NAME       = "student_analyzer.db"
APP_TITLE     = "Student Performance Analyzer"
WINDOW_SIZE   = "1300x900"

PRIMARY_COLOR    = "#3E8EDE"
BACKGROUND_COLOR = "#F8F9FA"
FONT_FAMILY      = "Segoe UI"

# ── Grade helper ──────────────────────────────────────────────────
def grade_from_gpa(gpa: float) -> str:
    if gpa >= 9: return "O"
    if gpa >= 8: return "A+"
    if gpa >= 7: return "A"
    if gpa >= 6: return "B+"
    if gpa >= 5: return "B"
    if gpa >= 4: return "C"
    return "F"

# ── API keys (replace with yours) ─────────────────────────────────
OPENAI_API_KEY     = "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"
YOUTUBE_API_KEY    = "AIzaSyCJMdQ2A0-NJA5sNrwf70zpwXS0QJO4hwI"

# Toggle YouTube quota usage
YOUTUBE_API_ENABLED = True # ← switch to True only when you want live calls
