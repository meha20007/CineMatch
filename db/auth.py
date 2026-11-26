"""Accounts and per-account My List, stored in the same SQLite file.

Passwords are never stored: each one is salted and hashed with PBKDF2-HMAC-SHA256.
"""
import hashlib
import hmac
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

ITERATIONS = 200_000
# Each account becomes its own "viewer" in the recommender. Ids start high so they can
# never collide with the dataset's viewer ids (1..700 for the starter data, or an import).
ACCOUNT_VIEWER_BASE = 1_000_000
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,24}$")


def _connect(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path)


def init_auth(path):
    with closing(_connect(path)) as con, con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS accounts(
          username TEXT PRIMARY KEY COLLATE NOCASE,
          salt BLOB NOT NULL, pw_hash BLOB NOT NULL,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS watchlists(
          username TEXT COLLATE NOCASE, movie_id INTEGER,
          PRIMARY KEY(username, movie_id));
        CREATE TABLE IF NOT EXISTS list_meta(
          username TEXT COLLATE NOCASE, movie_id INTEGER,
          status TEXT DEFAULT 'want', rating INTEGER, pinned INTEGER DEFAULT 0,
          PRIMARY KEY(username, movie_id));
        CREATE TABLE IF NOT EXISTS account_ratings(
          username TEXT COLLATE NOCASE, movie_id INTEGER, rating REAL,
          PRIMARY KEY(username, movie_id));
        """)
        # Migration: older databases have accounts without a viewer id.
        cols = [r[1] for r in con.execute("PRAGMA table_info(accounts)")]
        if "viewer_id" not in cols:
            con.execute("ALTER TABLE accounts ADD COLUMN viewer_id INTEGER")
        nxt = con.execute("SELECT COALESCE(MAX(viewer_id), ?) FROM accounts", (ACCOUNT_VIEWER_BASE,)).fetchone()[0]
        for (name,) in con.execute("SELECT username FROM accounts WHERE viewer_id IS NULL ORDER BY created_at, rowid").fetchall():
            nxt += 1
            con.execute("UPDATE accounts SET viewer_id = ? WHERE username = ?", (nxt, name))


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)


def register(path, username, password):
    """Create an account. Returns (ok, message_or_canonical_username)."""
    username = (username or "").strip()
    if not USERNAME_RE.match(username):
        return False, "Username must be 3-24 characters: letters, numbers, . _ -"
    if len(password or "") < 6:
        return False, "Password must be at least 6 characters."
    salt = os.urandom(16)
    try:
        with closing(_connect(path)) as con, con:
            nxt = con.execute("SELECT COALESCE(MAX(viewer_id), ?) + 1 FROM accounts",
                              (ACCOUNT_VIEWER_BASE,)).fetchone()[0]
            con.execute("INSERT INTO accounts(username, salt, pw_hash, viewer_id) VALUES(?,?,?,?)",
                        (username, salt, hash_password(password, salt), nxt))
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    return True, username


def verify(path, username, password):
    """Returns the canonical username if the credentials are right, else None."""
    with closing(_connect(path)) as con:
        row = con.execute("SELECT username, salt, pw_hash FROM accounts WHERE username = ?",
                          ((username or "").strip(),)).fetchone()
    if row is None:
        hash_password(password or "", b"\0" * 16)      # same work either way
        return None
    name, salt, stored = row
    return name if hmac.compare_digest(stored, hash_password(password or "", salt)) else None


def load_watchlist(path, username):
    with closing(_connect(path)) as con:
        rows = con.execute("SELECT movie_id FROM watchlists WHERE username = ? ORDER BY rowid",
                           (username,)).fetchall()
    return [int(r[0]) for r in rows]


def add_watch(path, username, movie_id):
    with closing(_connect(path)) as con, con:
        con.execute("INSERT OR IGNORE INTO watchlists(username, movie_id) VALUES(?,?)",
                    (username, int(movie_id)))


def remove_watch(path, username, movie_id):
    with closing(_connect(path)) as con, con:
        con.execute("DELETE FROM watchlists WHERE username = ? AND movie_id = ?",
                    (username, int(movie_id)))


def load_meta(path, username):
    """Status / star rating / pinned flag for each film on the account's My List."""
    with closing(_connect(path)) as con:
        rows = con.execute("SELECT movie_id, status, rating, pinned FROM list_meta WHERE username = ?",
                           (username,)).fetchall()
    return {int(m): {"status": st or "want", "rating": r, "pinned": bool(p)} for m, st, r, p in rows}


def save_meta(path, username, movie_id, status, rating, pinned):
    with closing(_connect(path)) as con, con:
        con.execute("INSERT OR REPLACE INTO list_meta(username, movie_id, status, rating, pinned) VALUES(?,?,?,?,?)",
                    (username, int(movie_id), status, rating, int(bool(pinned))))


def delete_meta(path, username, movie_id):
    with closing(_connect(path)) as con, con:
        con.execute("DELETE FROM list_meta WHERE username = ? AND movie_id = ?", (username, int(movie_id)))


def viewer_id(path, username):
    """The account's id inside the recommender (always >= ACCOUNT_VIEWER_BASE)."""
    with closing(_connect(path)) as con:
        row = con.execute("SELECT viewer_id FROM accounts WHERE username = ?", (username,)).fetchone()
    return int(row[0]) if row and row[0] is not None else None


def save_account_rating(path, username, movie_id, rating):
    """Store (or overwrite) one star rating the account gave to a film."""
    with closing(_connect(path)) as con, con:
        con.execute("INSERT OR REPLACE INTO account_ratings(username, movie_id, rating) VALUES(?,?,?)",
                    (username, int(movie_id), float(rating)))


def delete_account_rating(path, username, movie_id):
    with closing(_connect(path)) as con, con:
        con.execute("DELETE FROM account_ratings WHERE username = ? AND movie_id = ?", (username, int(movie_id)))


def load_account_ratings(path, username):
    """{movie_id: rating} for one account."""
    with closing(_connect(path)) as con:
        rows = con.execute("SELECT movie_id, rating FROM account_ratings WHERE username = ?", (username,)).fetchall()
    return {int(m): float(r) for m, r in rows}


def load_all_account_ratings(path):
    """[(viewer_id, movie_id, rating)] for every account, ready to join the recommender's data."""
    with closing(_connect(path)) as con:
        rows = con.execute("""SELECT a.viewer_id, r.movie_id, r.rating FROM account_ratings r
                              JOIN accounts a ON a.username = r.username
                              WHERE a.viewer_id IS NOT NULL""").fetchall()
    return [(int(v), int(m), float(r)) for v, m, r in rows]


def clear_account_ratings(path):
    """Used after a dataset import: old film ids may now mean different films."""
    with closing(_connect(path)) as con, con:
        n = con.execute("SELECT COUNT(*) FROM account_ratings").fetchone()[0]
        con.execute("DELETE FROM account_ratings")
    return n


def keep_only_saved(path, keep_ids):
    """Forget saved films (and their status/rating) whose ids are not in keep_ids."""
    ids = sorted({int(i) for i in keep_ids})
    marks = ",".join("?" * len(ids)) or "NULL"
    with closing(_connect(path)) as con, con:
        con.execute(f"DELETE FROM watchlists WHERE movie_id NOT IN ({marks})", ids)
        con.execute(f"DELETE FROM list_meta WHERE movie_id NOT IN ({marks})", ids)
        con.execute(f"DELETE FROM account_ratings WHERE movie_id NOT IN ({marks})", ids)
