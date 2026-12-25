from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
import os
import pytest
import storage
from app import app

sample = dict(name="Test Visitor", email="test@example.org", phone="9876543210",
              date="2099-10-20", time="18:00", guests=3)


@pytest.fixture(autouse=True)
def setup(tmp_path, monkeypatch):
    monkeypatch.delenv("SMTP_HOST", raising=False)
    monkeypatch.setenv("MAIL_PREVIEW_DIR", str(tmp_path / "outbox"))
    monkeypatch.setenv("ADMIN_PASSWORD", "test-only")
    monkeypatch.setattr(storage, "PATH", tmp_path / "test.db")
    if storage.MYSQL and os.getenv("MYSQL_DATABASE") != "dineflow_test":
        pytest.fail("Use a disposable database named dineflow_test")
    app.testing = True
    storage.init_db()
    with storage.transaction(write=True) as run:
        run("DELETE FROM reservations")
        run("DELETE FROM customers")


def book(**updates):
    return app.test_client().post("/api/reservations", json={**sample, **updates})


def test_fit_and_overlap():
    assert book().json["table_id"] == 2
    assert book(time="19:00").json["table_id"] == 6
    assert book(time="19:30").json["table_id"] == 2


@pytest.mark.parametrize("bad", [dict(guests=9), dict(guests=0), dict(date="2000-01-01"),
                                 dict(time="18:01"), dict(email="invalid"), dict(phone="-------")])
def test_validation(bad):
    assert book(**bad).status_code == 400


def test_admin():
    client = app.test_client()
    assert client.get("/admin").status_code == 302
    row = book(area="Window", guests=8).json
    assert row["status"] == "Pending"
    post(client, "/admin/login", password="test-only")
    assert b"T4" in client.get("/admin").data

    def update(status):
        return post(client, "/admin", reservation_id=row["reservation_id"], status=status)

    assert update("Confirmed").status_code == 302
    with storage.transaction() as run:
        assert run("SELECT status FROM reservations").fetchone()["status"] == "Confirmed"
    assert book(area="Window", guests=8).status_code == 409
    update("Cancelled")
    assert book(area="Window", guests=8).status_code == 201
    assert update("Confirmed").status_code == 409
    post(client, "/logout")
    assert client.get("/admin").status_code == 302


def test_race():
    barrier = Barrier(2)

    def submit(i):
        barrier.wait(timeout=5)
        return book(area="Window", guests=8, name=f"Guest {i}").status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(submit, range(2))) == [201, 409]
    response = app.test_client().get("/api/availability", query_string=dict(
        date=sample["date"], time="18:30", area="Window", guests=8))
    assert response.json["available"] == 0


def post(client, url, **data):
    client.get("/")
    with client.session_transaction() as session:
        data["csrf"] = session["csrf"]
    return client.post(url, data=data)


def member(email):
    client = app.test_client()
    assert post(client, "/register", name="Demo", email=email, password="test-secret").status_code == 302
    return client


def test_account_and_access(tmp_path):
    client = member("one@example.org")
    result = client.post("/api/reservations", json=sample)
    assert result.json["delivery"] == "preview"
    assert len(list((tmp_path/"outbox").glob("*.eml"))) == 1
    cancel_url = f"/bookings/{result.json['reservation_id']}/cancel"
    assert b"T2" in client.get("/bookings").data
    assert client.get("/admin").status_code == 302
    assert client.post(cancel_url).status_code == 400
    other = member("two@example.org")
    assert b"No reservations" in other.get("/bookings").data
    assert post(other, cancel_url).status_code == 404
    post(client, "/logout")
    assert client.get("/bookings").status_code == 302
    assert post(client, "/login", email="one@example.org", password="wrongpass").status_code == 200
    assert client.get("/bookings").status_code == 302
    assert post(client, "/login", email="one@example.org", password="test-secret").status_code == 302
    assert post(client, cancel_url).status_code == 302
    assert b'data-state="Cancelled"' in client.get("/bookings").data
    with storage.transaction() as run:
        assert run("SELECT email FROM reservations").fetchone()["email"] == "one@example.org"
        assert run("SELECT password_hash FROM customers").fetchone()["password_hash"] != "test-secret"


def test_guest_privacy():
    book()
    assert b"No reservations" in member(sample["email"]).get("/bookings").data


def test_suggestions_and_stats():
    book(area="Window", guests=8)
    client = app.test_client()
    result = client.get("/api/availability", query_string=dict(date=sample["date"], time="18:00", area="Window", guests=8))
    assert result.json["alternatives"] == ["19:30", "20:00"]
    post(client, "/admin/login", password="test-only")
    assert b"<span>Pending</span><b>1</b>" in client.get("/admin").data


def test_mail_failure(monkeypatch):
    from unittest.mock import patch
    monkeypatch.setenv("SMTP_HOST", "demo.invalid")
    with patch("notifications.smtplib.SMTP", side_effect=OSError):
        result = book()
    assert result.status_code == 201 and result.json["delivery"] == "failed"
    with storage.transaction() as run:
        assert run("SELECT status FROM reservations").fetchone()["status"] == "Pending"


def test_mail_transport(monkeypatch):
    from unittest.mock import patch
    monkeypatch.setenv("SMTP_HOST", "demo.invalid")
    with patch("notifications.smtplib.SMTP") as smtp:
        assert book().json["delivery"] == "sent"
        transport = smtp.return_value.__enter__.return_value
        transport.starttls.assert_called_once()
        assert transport.send_message.call_args.args[0]["To"] == sample["email"]


def test_area_and_manual():
    layout = app.test_client().get("/api/availability", query_string={**sample, "area":"Garden"}).json
    assert layout["available"] == 3 and len(layout["tables"]) == 12
    assert book(area="Garden").json["table_id"] == 10
    assert book(area="Garden", table_id=6).status_code == 409
    assert book(area="Garden", table_id=9).status_code == 409
    assert book(area="Garden", table_id=10).status_code == 409
    assert book(area="Garden", table_id=12).json["table_id"] == 12
    assert book(area="Other").status_code == 400
    assert book(table_id=13).status_code == 400


def staff_client():
    staff = app.test_client()
    post(staff, "/admin/login", password="test-only")
    return staff


def confirmed(client, staff):
    booking = client.post("/api/reservations", json=sample).json
    receipt = booking["receipt"]
    assert b"data:image" not in client.get(receipt).data
    assert app.test_client().get(receipt).status_code == 404
    post(staff, "/admin", reservation_id=booking["reservation_id"], status="Confirmed")
    with storage.transaction() as run:
        code = run("SELECT code FROM entry_passes WHERE reservation_id=?", (booking["reservation_id"],)).fetchone()["code"]
    assert b"data:image/png" in client.get(receipt).data
    return booking, code


def test_guest_and_revocation():
    client, staff = app.test_client(), staff_client()
    booking, code = confirmed(client, staff)
    storage.init_db()
    assert code.encode() in client.get(booking["receipt"]).data
    assert client.get("/admin/check-in").status_code == 302
    post(staff, "/admin", reservation_id=booking["reservation_id"], status="Cancelled")
    assert post(staff, "/admin/check-in", code=code).status_code == 404
    post(staff, "/admin", reservation_id=booking["reservation_id"], status="Confirmed")
    assert post(staff, "/admin/check-in", code=code).status_code == 404


def test_qr_admission(monkeypatch):
    from datetime import datetime
    from app import IST
    customer, staff = member("can@example.org"), staff_client()
    booking, code = confirmed(customer, staff)
    assert post(staff, "/admin/check-in", code="fake").status_code == 400
    assert post(staff, "/admin/check-in", code=code, admit="yes").status_code == 409
    monkeypatch.setattr("app.arrival_time", lambda: datetime(2099, 10, 20, 17, 45, tzinfo=IST))
    assert b"Confirm check-in" in post(staff, "/admin/check-in", code=code).data
    assert post(staff, "/admin/check-in", code=code, admit="yes").status_code == 302
    assert post(staff, "/admin/check-in", code=code, admit="yes").status_code == 409
    assert b"Checked in" in customer.get(booking["receipt"]).data
    assert post(customer, f"/bookings/{booking['reservation_id']}/cancel").status_code == 409
