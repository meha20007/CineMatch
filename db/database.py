import sqlite3
from pathlib import Path
import pandas as pd

def connect(path):
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    return sqlite3.connect(path)

def init_db(path):
    with connect(path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(user_id INTEGER PRIMARY KEY);
        CREATE TABLE IF NOT EXISTS movies(movie_id INTEGER PRIMARY KEY,title TEXT,genres TEXT);
        CREATE TABLE IF NOT EXISTS ratings(user_id INTEGER,movie_id INTEGER,rating REAL,
          PRIMARY KEY(user_id,movie_id));
        CREATE TABLE IF NOT EXISTS recommendations(
          id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,movie_id INTEGER,
          predicted_rating REAL,created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)

def save_dataset(path, users, movies, ratings):
    init_db(path)
    with connect(path) as con:
        con.execute("DELETE FROM recommendations")
        con.execute("DELETE FROM ratings")
        con.execute("DELETE FROM movies")
        con.execute("DELETE FROM users")
        users[["user_id"]].drop_duplicates().to_sql("users",con,if_exists="append",index=False)
        movies[["movie_id","title","genres"]].drop_duplicates("movie_id").to_sql("movies",con,if_exists="append",index=False)
        ratings[["user_id","movie_id","rating"]].to_sql("ratings",con,if_exists="append",index=False)

def load_dataset(path):
    init_db(path)
    with connect(path) as con:
        u=pd.read_sql_query("SELECT user_id FROM users",con)
        m=pd.read_sql_query("SELECT movie_id,title,genres FROM movies",con)
        r=pd.read_sql_query("SELECT user_id,movie_id,rating FROM ratings",con)
    return u,m,r

def save_recommendations(path,user_id,recs):
    with connect(path) as con:
        for row in recs.itertuples(index=False):
            con.execute("INSERT INTO recommendations(user_id,movie_id,predicted_rating) VALUES(?,?,?)",
                        (int(user_id),int(row.movie_id),float(row.predicted_rating)))
