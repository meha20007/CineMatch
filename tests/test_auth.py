import os
import tempfile
from db import auth


def _db():
    d = tempfile.mkdtemp()
    path = os.path.join(d, "t.db")
    auth.init_auth(path)
    return path


def test_register_and_login():
    p = _db()
    assert auth.register(p, "Maya_01", "secret1") == (True, "Maya_01")
    assert auth.verify(p, "maya_01", "secret1") == "Maya_01"      # case-insensitive username
    assert auth.verify(p, "Maya_01", "wrong") is None
    assert auth.verify(p, "nobody", "secret1") is None


def test_validation_and_duplicates():
    p = _db()
    assert not auth.register(p, "ab", "secret1")[0]
    assert not auth.register(p, "good_name", "123")[0]
    assert auth.register(p, "good_name", "secret1")[0]
    assert not auth.register(p, "GOOD_NAME", "another1")[0]


def test_password_is_not_stored_in_plain_text():
    p = _db()
    auth.register(p, "sam", "hunter22")
    raw = open(p, "rb").read()
    assert b"hunter22" not in raw


def test_watchlist_roundtrip():
    p = _db()
    auth.register(p, "sam", "hunter22")
    auth.add_watch(p, "sam", 5); auth.add_watch(p, "sam", 5); auth.add_watch(p, "sam", 9)
    assert auth.load_watchlist(p, "sam") == [5, 9]
    auth.remove_watch(p, "sam", 5)
    assert auth.load_watchlist(p, "sam") == [9]
