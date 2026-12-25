"""Loaded from PythonAnywhere's Web tab WSGI file."""
import json
import os
import sys
from pathlib import Path

home = Path.home()
project = home / "dineflow"
sys.path.insert(0, str(project))
config = json.loads((home / ".dineflow-private.json").read_text())
os.environ.update(ADMIN_PASSWORD=config["ADMIN_PASSWORD"], FLASK_SECRET_KEY=config["FLASK_SECRET_KEY"],
                  HTTPS_ONLY="1", DB_ENGINE="sqlite", MAIL_PREVIEW_DIR=str(home / ".dineflow-mail"))
from app import app as application, init_db
init_db()
