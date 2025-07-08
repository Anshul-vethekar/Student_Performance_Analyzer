# core/otp_sender.py
import random
import smtplib
from email.mime.text import MIMEText
from config.settings import OTP_EMAIL, OTP_APP_PASSWORD

def generate_otp():
    return str(random.randint(100000, 999999))

def send_otp(recipient_email, otp):
    msg = MIMEText(f"Your verification OTP is: {otp}")
    msg["Subject"] = "Your Student Performance Analyzer OTP"
    msg["From"] = OTP_EMAIL
    msg["To"] = recipient_email

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(OTP_EMAIL, OTP_APP_PASSWORD)
        server.send_message(msg)
