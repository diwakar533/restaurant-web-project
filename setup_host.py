import getpass
import json
import os
import secrets
from pathlib import Path

os.umask(0o077)
config = Path.home() / ".dineflow-private.json"
if not config.exists():
    while True:
        password = getpass.getpass("Choose a new staff password (12 or more characters, typing is hidden): ")
        if len(password) >= 12 and password == getpass.getpass("Repeat staff password: "):
            break
        print("Too short or passwords did not match. Try again.")
    with config.open("x") as dest:
        json.dump(dict(FLASK_SECRET_KEY=secrets.token_hex(32), ADMIN_PASSWORD=password),dest)
else:
    print("Keeping existing DineFlow password and session secret.")
from pa_entry import application
with application.test_client() as client:
    assert client.get("/", base_url="https://localhost").status_code == 200
print("DineFlow ready. Copy this Virtualenv path into the Web tab:")
print(Path.home() / "dineflow-env")

from zipfile import ZipFile, ZIP_DEFLATED
import re
import tempfile

home = Path.home()
project = home / "dineflow"
user = home.name.lower()
if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", user):
    raise SystemExit("Check your PythonAnywhere username before generating the proxy.")
origin = f"https://{user}.pythonanywhere.com"
with tempfile.TemporaryDirectory(dir=home) as tmp:
    temp = Path(tmp) / "Netlify_Live.zip"
    with ZipFile(temp, "w", ZIP_DEFLATED) as z:
        z.writestr("_redirects", f"/ {origin}/ 200!\n/* {origin}/:splat 200\n")
        z.writestr("index.html", f'<!doctype html><title>DineFlow</title><a href="{origin}/">Open DineFlow</a>')
        for file in (project / "static").iterdir():
            if file.is_file() and file.suffix in (".css",".js",".txt"):
                z.write(file, "static/" + file.name)
    temp.replace(home / "Netlify_Live.zip")
print("New PythonAnywhere web app: Manual configuration, Python 3.12")
print("Replace the new WSGI file contents with these two lines:")
print("from pathlib import Path")
print('exec((Path.home() / "dineflow" / "pa_entry.py").read_text())')
print("Save, force HTTPS and reload. Check:",origin + "/api/health")
print("Then download Netlify_Live.zip from Files and drop it on your existing Netlify project.")
