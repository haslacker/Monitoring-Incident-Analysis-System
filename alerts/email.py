import smtplib
import os
from email.message import EmailMessage

def send_email(subject, body, mode="prod"):

    if mode == "demo":
        print("\n📧 DEMO EMAIL SENT")
        print("SUBJECT:", subject)
        print("BODY:", body)
        return

    sender = os.getenv("SENDER_EMAIL")
    password = os.getenv("APP_PASSWORD")
    smtp_server = os.getenv("SMTP_SERVER")
    recipient = os.getenv("RECIPIENT_EMAIL")

    # Validate config BEFORE connecting
    if not all([sender, password, smtp_server, recipient]):
        print("❌ Email config missing — skipping email")
        return

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL(smtp_server, 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
        print("✅ Email sent")

    except Exception as e:
        print(f"❌ Email failed: {e}")