"""SQLite storage: users, sessions, cases, feedback."""
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import date

from deadlines import status, timeline

DB = os.environ.get("DB_PATH", "app.db")
KEYS = ("cheque", "presented", "informed", "notice_sent", "notice_received")
failures = {}


def run(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        con.executescript(
            "CREATE TABLE IF NOT EXISTS users(name TEXT PRIMARY KEY, salt BLOB, hash BLOB);"
            "CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, name TEXT, expires REAL);"
            "CREATE TABLE IF NOT EXISTS cases(id INTEGER PRIMARY KEY, owner TEXT, title TEXT, dates TEXT);"
            "CREATE TABLE IF NOT EXISTS audit(at REAL, owner TEXT, action TEXT);"
            "CREATE TABLE IF NOT EXISTS feedback(owner TEXT, claim TEXT, source TEXT, correct INTEGER);")
        return con.execute(sql, args).fetchall()


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def register(name, password):
    if not name.strip() or len(password) < 10:
        raise ValueError("Enter a name and a password of at least 10 characters")
    if run("SELECT 1 FROM users WHERE name=?", (name,)):
        raise ValueError("Name already taken")
    salt = os.urandom(16)
    run("INSERT INTO users VALUES(?,?,?)", (name, salt, digest(password, salt)))


def login(name, password):
    recent = [t for t in failures.get(name, []) if time.time() - t < 300]
    if len(recent) >= 5:
        raise PermissionError("Too many attempts; wait 5 minutes")
    row = run("SELECT salt, hash FROM users WHERE name=?", (name,))
    if not row or not hmac.compare_digest(digest(password, row[0][0]), row[0][1]):
        failures[name] = recent + [time.time()]
        raise PermissionError("Wrong name or password")
    token = secrets.token_urlsafe(32)
    run("INSERT INTO sessions VALUES(?,?,?)", (token, name, time.time() + 8 * 3600))
    return token


def user(token):
    row = run("SELECT name FROM sessions WHERE token=? AND expires>?", (token, time.time()))
    if not row:
        raise PermissionError("Please log in")
    return row[0][0]


def calculate(body):
    return timeline(*[date.fromisoformat(body[k]) if body.get(k) else None for k in KEYS])


def add_case(owner, title, body):
    calculate(body)  # validate before saving
    run("INSERT INTO cases(owner,title,dates) VALUES(?,?,?)",
        (owner, title or "Untitled", json.dumps({k: body.get(k) for k in KEYS})))


def dashboard(owner, today=None):
    today, out = today or date.today(), []
    for title, raw in run("SELECT title, dates FROM cases WHERE owner=?", (owner,)):
        dates, warnings = calculate(json.loads(raw))
        if "payment_due_by" not in dates:
            step = "send_notice_by" if not json.loads(raw).get("notice_sent") else None
        else:
            step = "payment_due_by" if today <= dates["payment_due_by"] else "file_complaint_by"
        day = dates.get(step)
        out.append({"title": title, "step": step or "record when notice was received",
                    "date": day.isoformat() if day else None,
                    "status": status(day, today) if day else "", "warnings": warnings})
    return sorted(out, key=lambda c: c["date"] or "9999")
