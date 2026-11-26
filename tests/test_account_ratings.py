"""A logged-in member's own ratings must work like any viewer's: compare, neighbours, picks."""
import os
import sqlite3
import tempfile

import pandas as pd

from db import auth
from math_engine.recommender import MovieRecommender
from utils.data import demo_data


def _db():
    path = os.path.join(tempfile.mkdtemp(), "t.db")
    auth.init_auth(path)
    return path


def test_every_account_gets_its_own_high_viewer_id():
    p = _db()
    auth.register(p, "anna", "secret1")
    auth.register(p, "ben", "secret1")
    a, b = auth.viewer_id(p, "anna"), auth.viewer_id(p, "ben")
    assert a >= auth.ACCOUNT_VIEWER_BASE and b == a + 1          # never collides with dataset viewers 1..700


def test_old_database_without_viewer_ids_is_migrated_and_keeps_accounts():
    path = os.path.join(tempfile.mkdtemp(), "old.db")
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE accounts(username TEXT PRIMARY KEY COLLATE NOCASE, salt BLOB NOT NULL, "
                "pw_hash BLOB NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    salt = os.urandom(16)
    con.execute("INSERT INTO accounts(username, salt, pw_hash) VALUES(?,?,?)", ("old_user", salt, auth.hash_password("secret1", salt)))
    con.commit(); con.close()
    auth.init_auth(path)
    auth.init_auth(path)                                          # safe to run twice
    assert auth.verify(path, "old_user", "secret1") == "old_user"  # password still works
    assert auth.viewer_id(path, "old_user") == auth.ACCOUNT_VIEWER_BASE + 1


def test_account_ratings_roundtrip_overwrite_delete_and_cleanup():
    p = _db()
    auth.register(p, "anna", "secret1")
    auth.save_account_rating(p, "anna", 3, 4); auth.save_account_rating(p, "anna", 3, 2); auth.save_account_rating(p, "anna", 9, 5)
    assert auth.load_account_ratings(p, "anna") == {3: 2.0, 9: 5.0}
    vid = auth.viewer_id(p, "anna")
    assert sorted(auth.load_all_account_ratings(p)) == [(vid, 3, 2.0), (vid, 9, 5.0)]
    auth.delete_account_rating(p, "anna", 3)
    assert auth.load_account_ratings(p, "anna") == {9: 5.0}
    auth.keep_only_saved(p, [1, 2])                               # dataset upgrade drops ids that changed meaning
    assert auth.load_account_ratings(p, "anna") == {}
    auth.save_account_rating(p, "anna", 9, 5)
    assert auth.clear_account_ratings(p) == 1


def _member_copying(viewer_id, ratings):
    mine = ratings[ratings.user_id == viewer_id]
    return pd.DataFrame({"user_id": auth.ACCOUNT_VIEWER_BASE + 1, "movie_id": mine.movie_id.values,
                         "rating": mine.rating.values})


def test_member_ratings_give_neighbours_and_recommendations():
    users, movies, ratings = demo_data()
    sizes = ratings.groupby("user_id").size()
    twin = int(sizes[(sizes >= 25) & (sizes <= 40)].index[0])     # a mid-sized, realistic viewer
    me = auth.ACCOUNT_VIEWER_BASE + 1
    mine = _member_copying(twin, ratings)
    model = MovieRecommender(pd.concat([ratings, mine], ignore_index=True), movies, min_common=5)

    sim, common = model.cosine_similarity(me, twin)
    assert common == len(mine) and sim > 0.999                    # identical ratings -> identical taste
    assert int(model.compare_user_similarity(me).iloc[0].other_user) == twin
    recs = model.recommend(me, n=5)
    assert len(recs) == 5 and not set(recs.movie_id) & set(mine.movie_id)   # only films not yet rated


def test_rating_everything_the_same_gives_no_taste_signal():
    users, movies, ratings = demo_data()
    me = auth.ACCOUNT_VIEWER_BASE + 1
    popular = ratings.movie_id.value_counts().index[:12]
    mine = pd.DataFrame({"user_id": me, "movie_id": popular, "rating": 5.0})
    model = MovieRecommender(pd.concat([ratings, mine], ignore_index=True), movies, min_common=5)
    assert model.recommend(me, n=5).empty                          # mean-centred, all-5s is a flat vector


def test_too_few_ratings_gives_no_picks_yet():
    users, movies, ratings = demo_data()
    me = auth.ACCOUNT_VIEWER_BASE + 1
    first = ratings.movie_id.value_counts().index[:3]
    mine = pd.DataFrame({"user_id": me, "movie_id": first, "rating": [5.0, 4.0, 3.0]})
    model = MovieRecommender(pd.concat([ratings, mine], ignore_index=True), movies, min_common=5)
    assert model.recommend(me, n=5).empty                          # needs MIN_COMMON shared films first
