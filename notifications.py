"""Send after commit. Without SMTP, write private .eml previews for local demos."""
import os
import secrets
import smtplib
import ssl
from email.message import EmailMessage
from pathlib import Path
from flask import current_app


def notify(row):
    try:
        message = EmailMessage()
        message["To"] = row["email"]
        message["From"] = os.getenv("MAIL_FROM", "demo@dineflow.invalid")
        message["Subject"] = f"DineFlow • Booking #{row['id']} • {row['status']}"
        message.set_content(
            f"Hello {row['name']},\n\nYour reservation is {row['status'].lower()}.\n"
            f"{row['reservation_date']} at {row['reservation_time']} IST\n"
            f"Table T{row['table_id']} · {row['guests']} guests · 90 minutes\n\n"
            "Pending requests need staff confirmation.\nDineFlow")
        host = os.getenv("SMTP_HOST")
        if not host:
            directory = Path(os.getenv("MAIL_PREVIEW_DIR", "instance/outbox"))
            directory.mkdir(parents=True, exist_ok=True, mode=0o700)
            path = directory / f"{row['id']}-{row['status']}-{secrets.token_hex(5)}.eml"
            path.write_bytes(message.as_bytes())
            return "preview"
        with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=7) as server:
            server.starttls(context=ssl.create_default_context())
            if os.getenv("SMTP_USER"):
                server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
            server.send_message(message)
        return "sent"
    except Exception:
        current_app.logger.warning("Email failed for reservation %s", row["id"])
        return "failed"
