# DineFlow · Smart Restaurant Reservation System

[Open the live demo](https://radiant-semolina-a8227b.netlify.app/)

DineFlow lets guests choose a table at one restaurant, track a reservation and present a QR pass at the door. The restaurant has 12 tables across window, indoor and garden seating. Each area has tables for 2, 4, 6 and 8 guests.

## Try the booking flow

1. Sign in before booking to keep a history, or continue as a guest. Use fictional details for the demo.
2. Select a future date, arrival time and party size. Pick a table on the seating plan or choose automatic assignment.
3. Open the receipt. A pending request holds the table for the selected time. Staff can confirm or cancel it.
4. After confirmation, refresh the receipt to see a QR pass. Staff can scan it once, from 30 minutes before the reservation until the end of the 90-minute slot.

## How it works

The HTML, CSS and JavaScript interface calls a Python Flask backend. SQLite stores customer accounts, table capacities, bookings, account links and entry passes. The deployed demo uses Netlify for routing and static files, with Flask and SQLite on PythonAnywhere.

For a group of three, automatic assignment picks the smallest available table with at least three seats. The server checks for overlapping bookings again inside a database transaction before saving. If two customers request the same table, the second request sees the first booking and can choose another table.

## Run locally

Install Python 3.11 or 3.12. On Windows, double-click `run_windows.bat` or use PowerShell from the project folder.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe local_demo.py
```

Choose a temporary staff password at the prompt. Open [the restaurant](http://127.0.0.1:5000/) and use a separate private window for [staff](http://127.0.0.1:5000/admin). The app creates a local database on first launch.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
.\.venv\Scripts\python.exe -m pytest -q
```

The default tests use temporary SQLite databases. They cover validation, table selection, conflicting bookings, account access, cancellation and QR verification. The [CI workflow](.github/workflows/tests.yml) also tests MySQL against a disposable database.

## Project guide

| File | Purpose |
| --- | --- |
| app.py | Flask routes, authentication, reservations and check-in |
| storage.py and schema.sql | Database transactions, table allocation and data model |
| templates/ and static/ | Customer and staff pages, interactive floor plan and QR scanning |
| menu.py | Menu categories and dishes |
| notifications.py | Email previews and optional SMTP delivery |
| test_booking.py | Automated tests |

This is a portfolio demo. Reviews and offers are examples. Email previews are saved locally unless SMTP is configured. The live demo uses sample restaurant details. Keep private configuration, email previews and database files out of Git. QR scanning uses [jsQR](static/jsQR-LICENSE.txt).
