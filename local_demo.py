import getpass
import os
import webbrowser
from threading import Timer
from app import app, init_db

if __name__ == "__main__":
    while not os.getenv("ADMIN_PASSWORD"):
        os.environ["ADMIN_PASSWORD"] = getpass.getpass("Choose a temporary staff password (hidden): ")
    init_db()
    Timer(1, webbrowser.open, args=("http://127.0.0.1:5000/",)).start()
    app.run()
