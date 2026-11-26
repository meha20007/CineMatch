from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------- starter catalogue
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _tiny_demo():
    """Twelve films and eight viewers: only used if the starter data files are missing."""
    movies=pd.DataFrame([
      (1,"Interstellar (2014)","Adventure|Drama|Sci-Fi"),
      (2,"Inception (2010)","Action|Sci-Fi|Thriller"),
      (3,"The Dark Knight (2008)","Action|Crime|Drama"),
      (4,"The Matrix (1999)","Action|Sci-Fi"),
      (5,"Titanic (1997)","Drama|Romance"),
      (6,"The Notebook (2004)","Drama|Romance"),
      (7,"Toy Story (1995)","Animation|Comedy|Family"),
      (8,"Finding Nemo (2003)","Animation|Adventure|Family"),
      (9,"Gladiator (2000)","Action|Drama"),
      (10,"La La Land (2016)","Comedy|Drama|Romance"),
      (11,"Arrival (2016)","Drama|Sci-Fi"),
      (12,"The Avengers (2012)","Action|Adventure|Sci-Fi"),
    ],columns=["movie_id","title","genres"])
    raw={
      1:[5,5,4,5,2,1,2,1,4,1,5,4],
      2:[5,4,5,5,1,2,1,2,4,1,5,5],
      3:[4,5,5,4,2,1,2,1,5,1,4,5],
      4:[1,2,1,2,5,5,4,4,2,5,2,1],
      5:[2,1,2,1,5,4,5,5,2,4,1,2],
      6:[4,4,5,5,2,1,1,2,5,1,4,5],
      7:[1,2,1,1,4,5,5,4,1,5,2,1],
      8:[5,4,5,4,1,2,2,1,4,2,5,5],
    }
    rows=[]
    for uid,vals in raw.items():
        for mid,val in enumerate(vals,1):
            if mid not in {(uid*2)%12+1,(uid*5)%12+1}:
                rows.append((uid,mid,float(val)))
    ratings=pd.DataFrame(rows,columns=["user_id","movie_id","rating"])
    users=pd.DataFrame({"user_id":sorted(ratings.user_id.unique())})
    return users,movies,ratings


def demo_data():
    """Starter dataset: 2,000 films and 700 viewers with real ratings (MovieTweetings, MIT licence).

    Built by tools/build_starter_data.py. Films 1-12 are the original demo films, so their posters
    in assets/posters keep matching. Ratings are on a 0.5-5 star scale.
    """
    movies_file = DATA_DIR / "starter_movies.csv"
    ratings_file = DATA_DIR / "starter_ratings.csv.gz"
    if not (movies_file.is_file() and ratings_file.is_file()):
        return _tiny_demo()
    movies = pd.read_csv(movies_file, encoding="utf-8")
    ratings = pd.read_csv(ratings_file)
    ratings["user_id"] = ratings.user_id.astype(int)
    ratings["movie_id"] = ratings.movie_id.astype(int)
    users = pd.DataFrame({"user_id": sorted(ratings.user_id.unique())})
    return users, movies, ratings


def load_movielens_uploads(ratings_file,movies_file):
    ratings=pd.read_csv(ratings_file)
    movies=pd.read_csv(movies_file)
    required_r={"userId","movieId","rating"}
    required_m={"movieId","title","genres"}
    if not required_r.issubset(ratings.columns) or not required_m.issubset(movies.columns):
        raise ValueError("Expected MovieLens columns: ratings(userId,movieId,rating) and movies(movieId,title,genres).")
    ratings=ratings.rename(columns={"userId":"user_id","movieId":"movie_id"})
    movies=movies.rename(columns={"movieId":"movie_id"})
    ratings=ratings[["user_id","movie_id","rating"]].dropna()
    movies=movies[["movie_id","title","genres"]].dropna(subset=["movie_id","title"])
    ratings.user_id=ratings.user_id.astype(int); ratings.movie_id=ratings.movie_id.astype(int)
    movies.movie_id=movies.movie_id.astype(int)
    users=pd.DataFrame({"user_id":sorted(ratings.user_id.unique())})
    return users,movies,ratings
