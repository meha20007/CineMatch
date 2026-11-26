"""Rebuild data/starter_movies.csv and data/starter_ratings.csv.gz from the MovieTweetings dataset.

MovieTweetings (c) 2013 Simon Dooms, MIT licence - https://github.com/sidooms/MovieTweetings
Usage: python tools/build_starter_data.py movies.dat ratings.dat
The first twelve films keep ids 1-12 so the poster files in assets/posters keep matching.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MAX_MOVIES = 2000
MAX_VIEWERS = 700
MIN_RATINGS_PER_VIEWER = 30
DROP_GENRES = {"Short", "Adult", "News", "Reality-TV", "Talk-Show", "Game-Show"}
ORIGINAL = ["Interstellar (2014)", "Inception (2010)", "The Dark Knight (2008)", "The Matrix (1999)",
            "Titanic (1997)", "The Notebook (2004)", "Toy Story (1995)", "Finding Nemo (2003)",
            "Gladiator (2000)", "La La Land (2016)", "Arrival (2016)", "The Avengers (2012)"]


def main(movies_path, ratings_path, out_dir):
    movies = pd.read_csv(movies_path, sep="::", engine="python", header=None, names=["mt_id", "title", "genres"],
                         encoding="utf-8", dtype={"mt_id": int})
    ratings = pd.read_csv(ratings_path, sep="::", engine="python", header=None,
                          names=["user", "mt_id", "rating", "ts"])
    movies = movies[movies.title.str.contains(r"\(\d{4}\)\s*$", regex=True, na=False)].copy()
    movies["genres"] = movies.genres.fillna("").map(
        lambda g: "|".join(x for x in g.split("|") if x and x not in DROP_GENRES))
    movies = movies[movies.genres != ""].drop_duplicates("mt_id")
    ratings = ratings[ratings.mt_id.isin(movies.mt_id)].drop_duplicates(["user", "mt_id"], keep="last")

    # catalogue: the twelve originals first, then the most-rated films
    counts = ratings.groupby("mt_id").size().sort_values(ascending=False)
    orig_rows = [movies[movies.title == t].iloc[0] for t in ORIGINAL]
    original_ids = [int(r.mt_id) for r in orig_rows]
    chosen = original_ids + [int(i) for i in counts.index if int(i) not in set(original_ids)][:MAX_MOVIES - 12]
    new_id = {mt: i + 1 for i, mt in enumerate(chosen)}
    cat = movies.set_index("mt_id").loc[chosen].reset_index()
    cat["movie_id"] = cat.mt_id.map(new_id)
    cat = cat[["movie_id", "title", "genres"]]

    # viewers: those with enough ratings of these films, sampled reproducibly
    r = ratings[ratings.mt_id.isin(chosen)]
    per_user = r.groupby("user").size()
    eligible = per_user[per_user >= MIN_RATINGS_PER_VIEWER].index.to_numpy()
    rng = np.random.default_rng(18)
    keep = np.sort(rng.choice(eligible, size=min(MAX_VIEWERS, len(eligible)), replace=False))
    r = r[r.user.isin(keep)]
    user_id = {u: i + 1 for i, u in enumerate(keep)}
    out = pd.DataFrame({"user_id": r.user.map(user_id), "movie_id": r.mt_id.map(new_id),
                        "rating": (r.rating.clip(lower=1) / 2.0)})          # IMDb 1-10 -> 0.5-5 stars
    out = out.sort_values(["user_id", "movie_id"])

    out_dir = Path(out_dir)
    cat.to_csv(out_dir / "starter_movies.csv", index=False, encoding="utf-8")
    out.to_csv(out_dir / "starter_ratings.csv.gz", index=False, compression="gzip")
    print(f"{len(cat)} films, {out.user_id.nunique()} viewers, {len(out)} ratings")
    print("ratings per film: min", out.groupby('movie_id').size().min(), "median", int(out.groupby('movie_id').size().median()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(__file__).resolve().parent.parent / "data")
