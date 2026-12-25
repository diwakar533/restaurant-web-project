"""Linux deployment entry point. Initialize the schema once before forking workers."""
import os
from storage import init_db

if __name__ == "__main__":
    for key in ("ADMIN_PASSWORD", "FLASK_SECRET_KEY"):
        if not os.getenv(key):
            raise SystemExit(f"Set {key} in your host's environment.")
    init_db()
    os.execlp("gunicorn", "gunicorn", "--no-control-socket", "--workers", "2", "--threads", "2",
              "--bind", "0.0.0.0:" + os.getenv("PORT", "8000"), "app:app")
