# utils/security.py
"""
Light‑weight helpers for:
• Simple math‑captcha (returns Q & correct answer)
• Sending one‑time‑password (OTP) e‑mail via Gmail SMTP
"""

import smtplib, ssl, random
from email.message import EmailMessage

# 1️⃣ ── Math captcha (very basic) ───────────────────────────────────────────
def math_captcha():
    """Return (question_text, answer_int)."""
    a, b = random.randint(1, 9), random.randint(1, 9)
    op   = random.choice(["+", "-"])
    q    = f"{a} {op} {b} = ?"
    ans  = a + b if op == "+" else a - b
    return q, ans


# 2️⃣ ── OTP sender via Gmail SMTP ──────────────────────────────────────────
#
# • You need a Gmail account with **2‑Step Verification ON** and an
#   **App Password** (16‑char).
# • Put that e‑mail + app‑password below.  **DO NOT commit to Git!**
#   In production load them from environment variables.

GMAIL_ADDRESS  = "studentanalyzerapp@gmail.com"
GMAIL_APP_PASS = "rwvo dkkw wpsd sxue"   # 16‑char app password

def send_otp(recipient_email: str, otp_code: str) -> bool:
    """
    Sends the six‑digit OTP to `recipient_email`.
    Returns True on success, False otherwise.
    """
    try:
        msg = EmailMessage()
        msg["Subject"] = "Your Student‑Analyzer OTP Code"
        msg["From"]    = GMAIL_ADDRESS
        msg["To"]      = recipient_email
        msg.set_content(
            f"Hello!\n\nYour one‑time password is:  {otp_code}\n\n"
            "Enter this code to finish registration.\n"
            "If you did not request it, please ignore this e‑mail."
        )

        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(GMAIL_ADDRESS, GMAIL_APP_PASS)
            server.send_message(msg)

        return True

    except Exception as e:
        print("❗ OTP send failed:", e)
        return False
