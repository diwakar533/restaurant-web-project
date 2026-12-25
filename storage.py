"""One transaction per operation. Both engines use the same booking rules."""
import os
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path

MYSQL = os.getenv("DB_ENGINE", "sqlite") == "mysql"
PATH = Path(__file__).with_name("dineflow_v2.db")


@contextmanager
def transaction(write=False):
    if MYSQL:
        import pymysql
        db = pymysql.connect(host=os.getenv("MYSQL_HOST", "localhost"),
                             port=int(os.getenv("MYSQL_PORT", "3306")),
                             unix_socket=os.getenv("MYSQL_SOCKET"),
                             user=os.environ["MYSQL_USER"], password=os.environ["MYSQL_PASSWORD"],
                             database=os.environ.get("MYSQL_DATABASE", "dineflow_v2"),
                             charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor)
    else:
        db = sqlite3.connect(PATH, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")

    def execute(sql, params=()):
        cursor = db.cursor()
        cursor.execute(sql.replace("?", "%s") if MYSQL else sql, params)
        return cursor

    try:
        if write:
            if MYSQL:
                # Every writer locks the same inventory rows before checking bookings.
                execute("SELECT id FROM dining_tables ORDER BY id FOR UPDATE").fetchall()
            else:
                execute("BEGIN IMMEDIATE")
        yield execute
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def init_db():
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    if not MYSQL:
        schema = schema.replace("INT AUTO_INCREMENT PRIMARY KEY", "INTEGER PRIMARY KEY")
        schema = schema.replace(" ENGINE=InnoDB", "").replace("INSERT IGNORE", "INSERT OR IGNORE")
    with transaction() as run:
        for statement in schema.split(";"):
            if statement.strip():
                run(statement)


        # Existing 2.0 confirmations also need an entry pass.
        rows = run("""SELECT r.id FROM reservations r LEFT JOIN entry_passes p
                      ON p.reservation_id=r.id WHERE r.status='Confirmed' AND p.code IS NULL""").fetchall()
        for row in rows:
            run("INSERT INTO entry_passes (reservation_id,code) VALUES (?,?)",
                (row["id"], secrets.token_hex(16)))


ZONES = ("Window", "Indoor", "Garden")


def zone(number):
    return ZONES[(number - 1) // 4]


def floor(run, day, time, guests, exclude=0):
    # Half-hour start times. Intervals touching at their endpoints are allowed.
    def minutes(value):
        hour, minute = map(int, value.split(":"))
        return hour * 60 + minute

    rows = run("""SELECT table_id, reservation_time FROM reservations
                  WHERE reservation_date=? AND status <> 'Cancelled' AND id <> ?""",
               (day, exclude)).fetchall()
    busy = {r["table_id"] for r in rows if abs(minutes(time) - minutes(r["reservation_time"])) < 90}
    tables = run("SELECT id,capacity FROM dining_tables ORDER BY capacity,id").fetchall()
    return [dict(id=r["id"], capacity=r["capacity"], zone=zone(r["id"]),
                 state="Reserved" if r["id"] in busy else
                 "Too small" if r["capacity"] < guests else "Available") for r in tables]


def suitable(layout, area=""):
    return [t["id"] for t in layout if t["state"] == "Available" and
            (not area or t["zone"] == area)]


def available(run, day, time, guests, exclude=0, area=""):
    return suitable(floor(run, day, time, guests, exclude), area)
