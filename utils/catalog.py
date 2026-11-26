"""Catalogue helpers: combine movies with rating statistics for the interface."""
import pandas as pd


def build_catalog(movies, ratings):
    """Movies + average rating, rating count and release year."""
    stats = (ratings.groupby("movie_id").rating
             .agg(avg_rating="mean", rating_count="count").reset_index())
    cat = movies.merge(stats, on="movie_id", how="left")
    cat["rating_count"] = cat["rating_count"].fillna(0).astype(int)
    year = cat["title"].astype(str).str.extract(r"\((\d{4})\)\s*$")[0]
    cat["year"] = pd.to_numeric(year, errors="coerce")
    return cat


def trending(cat, n=6):
    return cat.sort_values(["rating_count", "avg_rating"], ascending=False).head(n)


def top_rated(cat, n=6):
    """Highest average rating, ignoring titles with too few ratings to trust."""
    if cat.empty:
        return cat
    threshold = max(3, min(25, int(cat["rating_count"].quantile(0.75))))
    pool = cat[cat["rating_count"] >= threshold]
    if pool.empty:
        pool = cat[cat["rating_count"] > 0]
    return pool.sort_values(["avg_rating", "rating_count"], ascending=False).head(n)


ALL_GENRES = [
    "Action", "Adventure", "Animation", "Biography", "Children", "Comedy", "Crime",
    "Documentary", "Drama", "Family", "Fantasy", "Film-Noir", "History", "Horror",
    "IMAX", "Music", "Musical", "Mystery", "Romance", "Sci-Fi", "Sport", "Thriller",
    "War", "Western",
]


def genre_options(movies):
    """Every standard genre, plus any extra genre found in the loaded catalogue."""
    found = set(ALL_GENRES)
    for value in movies["genres"].dropna():
        for g in str(value).split("|"):
            g = g.strip()
            if g and g != "(no genres listed)":
                found.add(g)
    return sorted(found)


def favourite_genres(ratings, movies, user_id, top=3):
    """Genres a viewer rates above their own average most often."""
    own = ratings[ratings["user_id"] == user_id].merge(movies, on="movie_id")
    if own.empty:
        return []
    liked = own[own["rating"] >= own["rating"].mean()]
    counts = {}
    for value in liked["genres"].dropna():
        for g in str(value).split("|"):
            if g and g != "(no genres listed)":
                counts[g] = counts.get(g, 0) + 1
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return [g for g, _ in ranked[:top]]


def genre_counts(movies):
    """How many films carry each genre."""
    counts = {}
    for value in movies["genres"].dropna():
        for g in {x.strip() for x in str(value).split("|")}:
            if g and g != "(no genres listed)":
                counts[g] = counts.get(g, 0) + 1
    return counts
