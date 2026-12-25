import os
import base64
import io
import qrcode
from menu import MENU
import re
import secrets
from storage import init_db, transaction, available, floor, suitable, zone, ZONES
from datetime import date, datetime, timezone, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from notifications import notify
from collections import Counter
from flask import render_template, abort, flash
from flask import Flask, jsonify, request, session, redirect, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IST = timezone(timedelta(hours=5, minutes=30))
app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


SLOTS = {"17:00", "17:30", "18:00", "18:30", "19:00", "19:30", "20:00", "20:30", "21:00"}


def minutes(t):
    return int(t[:2])*60 + int(t[3:])


def clean(value, limit=254):
    return value.strip()[:limit] if isinstance(value, str) else ""


def valid_email(value):
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value))


@app.get("/")
def home():
    return render_template("index.html", menu=MENU, zones=ZONES)


@app.get("/api/health")
def health():
    return jsonify(status="ok", message="DineFlow backend is running")


@app.get("/api/availability")
@app.post("/api/reservations")
def create_reservation():
    preview = request.method in ("GET", "HEAD")
    if not preview and not request.is_json:
        return jsonify(error="JSON required"), 415
    data = request.args if preview else request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Expected a booking form."), 400
    restaurant_name = clean(data.get("restaurant_name"), 100) or "DineFlow"
    if restaurant_name != "DineFlow":
        return jsonify(error="Restaurant name must be DineFlow."), 400
    name = clean(data.get("name"), 100)
    address = clean(data.get("address"), 250)
    email = clean(data.get("email")).lower()
    if session.get("customer_id"):
        email = session["email"]
    phone = clean(data.get("phone"), 20)
    day = clean(data.get("date"))
    time = clean(data.get("time"))
    guests_text = str(data.get("guests", ""))
    if not re.fullmatch("[1-8]", guests_text):
        return jsonify(error="Choose between 1 and 8 guests."), 400
    guests = int(guests_text)
    try:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError
    except ValueError:
        return jsonify(error="Choose a valid date."), 400
    if time not in SLOTS:
        return jsonify(error="Please choose one of the listed reservation times."), 400
    now = datetime.now(IST)
    if day + " " + time <= now.strftime("%Y-%m-%d %H:%M"):
        return jsonify(error="Choose a future date and time in India."), 400
    area = data.get("area", "")
    if area not in ("", *ZONES):
        return jsonify(error="Choose a valid dining area."), 400
    selected = str(data.get("table_id", ""))
    if selected and not re.fullmatch(r"[1-9]|1[0-2]", selected):
        return jsonify(error="Choose a valid table."), 400
    if preview:
        with transaction() as run:
            layout = floor(run, day, time, guests)
            count = len(suitable(layout, area))
            alternatives = []
            if not count:
                for slot in sorted(SLOTS, key=lambda t: (abs(minutes(t)-minutes(time)), t)):
                    if day+" "+slot > now.strftime("%Y-%m-%d %H:%M") and available(run, day, slot, guests, area=area):
                        alternatives.append(slot)
                        if len(alternatives) == 2:
                            break
        return jsonify(tables=layout, available=count, duration_minutes=90, alternatives=alternatives)
    if not name or not valid_email(email):
        return jsonify(error="Enter your name and a valid email."), 400
    if not re.fullmatch(r"[+0-9() -]{7,20}", phone) or len(re.sub(r"[^0-9]", "", phone)) < 7:
        return jsonify(error="Enter a valid phone number."), 400
    with transaction(write=True) as run:
        choices = available(run, day, time, guests, area=area)
        if selected and int(selected) not in choices:
            return jsonify(error="That table is unavailable for this request. Please choose again."), 409
        if not choices:
            return jsonify(error="No matching table is free. Try another time."), 409
        table_id = int(selected) if selected else choices[0]
        cursor = run("""INSERT INTO reservations
            (table_id,restaurant_name,name,address,email,phone,reservation_date,reservation_time,guests,status,created_at)
            VALUES (?,?,?,?,?,?,?,?,?,'Pending',?)""",
            (table_id, restaurant_name, name, address, email, phone, day, time, guests, now.isoformat(timespec="seconds")))
        reservation_id = cursor.lastrowid
        if session.get("customer_id"):
            run("INSERT INTO customer_bookings (reservation_id,customer_id) VALUES (?,?)",
                (reservation_id, session["customer_id"]))
        row = run("SELECT * FROM reservations WHERE id=?", (reservation_id,)).fetchone()
    if not session.get("customer_id"):
        session["guest_ids"] = (session.get("guest_ids", []) + [reservation_id])[-20:]
    delivery = notify(row)
    return jsonify(message=f"Thank you, {name}! Table T{table_id} is on hold. Request #{reservation_id} is pending staff confirmation.", table_id=table_id, status="Pending",
                   reservation_id=reservation_id, delivery=delivery, receipt=f"/receipt/{reservation_id}"), 201



app.config["SESSION_COOKIE_SECURE"] = os.getenv("HTTPS_ONLY") == "1"
app.config["MAX_CONTENT_LENGTH"] = 16384


@app.context_processor
def form_token():
    return {"zone": zone, "csrf": session.setdefault("csrf", secrets.token_hex(24))}


@app.before_request
def check_form():
    # JSON bookings only accept application/json. No cross-origin access is enabled.
    if request.method == "POST" and request.endpoint != "create_reservation":
        if not session.get("csrf") or request.form.get("csrf") != session["csrf"]:
            abort(400, "Refresh the page and try again.")


@app.after_request
def no_cache(response):
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Frame-Options"] = "DENY"
    return response


@app.route("/register", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    register = request.path == "/register"
    staff = request.path == "/admin/login"
    if request.method == "POST":
        password = request.form.get("password", "")
        email = clean(request.form.get("email")).lower()
        name = clean(request.form.get("name"), 100)
        if staff:
            expected = os.getenv("ADMIN_PASSWORD")
            if expected and secrets.compare_digest(expected.encode(), password.encode()):
                session.clear()
                session["admin_logged_in"] = True
                return redirect("/admin")
            flash("Incorrect password." if expected else "Set ADMIN_PASSWORD before opening the dashboard.")
        elif not valid_email(email) or not 8 <= len(password) <= 128 or (register and not name):
            flash("Check your details. Use a valid email and an 8–128 character password.")
        else:
            hashed = generate_password_hash(password) if register else None
            with transaction(write=register) as run:
                row = run("SELECT * FROM customers WHERE email=?", (email,)).fetchone()
                if register and not row:
                    run("INSERT INTO customers (name,email,password_hash) VALUES (?,?,?)",
                        (name, email, hashed))
                    row = run("SELECT * FROM customers WHERE email=?", (email,)).fetchone()
                elif register:
                    row = None
            if row and check_password_hash(row["password_hash"], password):
                session.clear()
                session.update(customer_id=row["id"], name=row["name"], email=row["email"])
                return redirect("/bookings")
            flash("That email is already registered. Sign in instead." if register else "Check your email and password.")
    return render_template("login.html", register=register, staff=staff)


@app.post("/logout")
def logout():
    session.clear()
    return redirect("/")


def future(row):
    return row["reservation_date"]+" "+row["reservation_time"] > datetime.now(IST).strftime("%Y-%m-%d %H:%M")


@app.get("/bookings")
def bookings():
    if not session.get("customer_id"):
        return redirect("/login")
    with transaction() as run:
        rows = run("""SELECT r.*,p.checked_at FROM reservations r LEFT JOIN entry_passes p ON p.reservation_id=r.id JOIN customer_bookings b ON b.reservation_id=r.id
                      WHERE b.customer_id=? ORDER BY reservation_date DESC,reservation_time DESC""",
                   (session["customer_id"],)).fetchall()
    return render_template("dashboard.html", rows=rows, staff=False, future=future)


@app.post("/bookings/<int:booking_id>/cancel")
def cancel(booking_id):
    if not session.get("customer_id"):
        return redirect("/login")
    return change_status(booking_id, "Cancelled", session["customer_id"])


def change_status(booking_id, status, owner=None):
    with transaction(write=True) as run:
        if owner and not run("SELECT 1 FROM customer_bookings WHERE reservation_id=? AND customer_id=?",
                             (booking_id, owner)).fetchone():
            abort(404)
        row = run("SELECT * FROM reservations WHERE id=?", (booking_id,)).fetchone()
        if not row:
            abort(404)
        if run("SELECT checked_at FROM entry_passes WHERE reservation_id=? AND checked_at IS NOT NULL", (booking_id,)).fetchone():
            abort(409, "This party has already checked in.")
        if not future(row):
            abort(409, "This booking has already started.")
        if status == row["status"]:
            return redirect("/bookings" if owner else "/admin")
        if row["status"] == "Cancelled":
            free = available(run, row["reservation_date"], row["reservation_time"], row["guests"], booking_id)
            if row["table_id"] not in free:
                abort(409, "The original table is now taken. Refresh your dashboard.")
        run("UPDATE reservations SET status=? WHERE id=?", (status, booking_id))
        run("DELETE FROM entry_passes WHERE reservation_id=?", (booking_id,))
        if status == "Confirmed":
            run("INSERT INTO entry_passes (reservation_id,code) VALUES (?,?)",
                (booking_id, secrets.token_hex(16)))
    delivery = notify(dict(row, status=status))
    flash(f"Booking #{booking_id} updated to {status}." +
          (" Email could not be sent." if delivery == "failed" else ""))
    return redirect("/bookings" if owner else "/admin")


@app.route("/admin", methods=["GET", "POST"])
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect("/admin/login")
    if request.method == "POST":
        status = request.form.get("status")
        booking_id = request.form.get("reservation_id", type=int)
        if status not in ("Confirmed", "Cancelled", "Pending") or not booking_id:
            abort(400)
        return change_status(booking_id, status)
    with transaction() as run:
        rows = run("SELECT r.*,p.checked_at FROM reservations r LEFT JOIN entry_passes p ON p.reservation_id=r.id ORDER BY r.id DESC").fetchall()
    counts = Counter(row["status"] for row in rows)
    seats = sum(row["guests"] for row in rows if row["status"] == "Confirmed")
    hours = Counter(row["reservation_time"] for row in rows if row["status"] != "Cancelled")
    return render_template("dashboard.html", staff=True, rows=rows, counts=counts,
                           seats=seats, hours=hours, peak=max(hours.values(), default=1),
                           slots=sorted(SLOTS), future=future)


@app.get("/receipt/<int:booking_id>")
def receipt(booking_id):
    with transaction() as run:
        row = run("""SELECT r.*, b.customer_id, p.code, p.checked_at FROM reservations r
                     LEFT JOIN customer_bookings b ON b.reservation_id=r.id
                     LEFT JOIN entry_passes p ON p.reservation_id=r.id WHERE r.id=?""", (booking_id,)).fetchone()
    if not row:
        abort(404)
    if row["customer_id"]:
        allowed = row["customer_id"] == session.get("customer_id")
    else:
        allowed = booking_id in session.get("guest_ids", [])
    if not allowed and not session.get("admin_logged_in"):
        abort(404)
    image = None
    if row["status"] == "Confirmed" and row["code"] and not row["checked_at"]:
        buffer = io.BytesIO()
        qrcode.make(row["code"]).save(buffer, format="PNG")
        image = base64.b64encode(buffer.getvalue()).decode()
    return render_template("receipt.html", r=row, image=image)


def arrival_time():
    return datetime.now(IST)


@app.route("/admin/check-in", methods=["GET", "POST"])
def check_in():
    if not session.get("admin_logged_in"):
        return redirect("/admin/login")
    if request.method == "GET":
        return render_template("scan.html")
    code = request.form.get("code", "").strip().lower()
    if not re.fullmatch("[a-f0-9]{32}", code):
        return render_template("scan.html", error="Unrecognized pass. Scan a DineFlow receipt."), 400
    with transaction(write=True) as run:
        row = run("""SELECT r.*, p.checked_at FROM entry_passes p JOIN reservations r
                     ON p.reservation_id=r.id WHERE p.code=?""", (code,)).fetchone()
        if not row or row["status"] != "Confirmed":
            return render_template("scan.html", error="Pass invalid or cancelled."), 404
        if row["checked_at"]:
            return render_template("scan.html", error="Already checked in. Do not admit again."), 409
        start = datetime.fromisoformat(row["reservation_date"]+"T"+row["reservation_time"]).replace(tzinfo=IST)
        now = arrival_time()
        eligible = start - timedelta(minutes=30) <= now < start + timedelta(minutes=90)
        if request.form.get("admit") != "yes" or not eligible:
            return render_template("scan.html", r=row, code=code, eligible=eligible), 200 if eligible else 409
        run("UPDATE entry_passes SET checked_at=? WHERE code=?", (now.isoformat(timespec="seconds"), code))
    flash(f"Checked in • {row['name']} • Table T{row['table_id']} • {row['guests']} guests")
    return redirect("/admin/check-in")


if __name__ == "__main__":
    init_db()
    app.run()
