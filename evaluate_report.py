"""Reproducible held-out evaluation for the CineMatch MovieTweetings starter data.

The evaluator reads the bundled MovieTweetings CSVs and does not change the app
database or recommender. Similarities and user means are computed from training
ratings only. Collaborative-filtering predictions follow the app's
mean-centered, similarity-weighted deviation formula and 0.5-to-5 rating bounds.
"""

from __future__ import annotations

import argparse
import math
import random
from pathlib import Path
from typing import Callable

import pandas as pd

TEST_FRACTION = 0.30
MIN_COMMON = 5
NEIGHBOR_K = 20
RATING_MIN = 0.5
RATING_MAX = 5.0
DATA_DIR = Path(__file__).resolve().parent / "data"


def load_movietweetings(ratings_path: Path, movies_path: Path) -> pd.DataFrame:
    """Load and validate the bundled MovieTweetings ratings and movie catalogue."""
    ratings = pd.read_csv(ratings_path)
    movies = pd.read_csv(movies_path)
    required_ratings = {"user_id", "movie_id", "rating"}
    required_movies = {"movie_id", "title", "genres"}

    if not required_ratings.issubset(ratings.columns):
        raise ValueError(
            f"{ratings_path} must contain columns {sorted(required_ratings)}."
        )
    if not required_movies.issubset(movies.columns):
        raise ValueError(
            f"{movies_path} must contain columns {sorted(required_movies)}."
        )
    if ratings.empty or movies.empty:
        raise ValueError("The MovieTweetings files must not be empty.")
    if ratings[list(required_ratings)].isna().any().any():
        raise ValueError("The ratings file contains missing required values.")
    if movies["movie_id"].isna().any() or movies["title"].isna().any():
        raise ValueError("The movies file contains missing movie IDs or titles.")

    ratings = ratings[["user_id", "movie_id", "rating"]].copy()

    for column in ("user_id", "movie_id"):
        numeric = pd.to_numeric(ratings[column], errors="raise")
        if not (numeric % 1 == 0).all():
            raise ValueError(f"{column} values must be integers.")
        ratings[column] = numeric.astype(int)
    ratings["rating"] = pd.to_numeric(ratings["rating"], errors="raise").astype(float)
    movie_ids = pd.to_numeric(movies["movie_id"], errors="raise")
    if not (movie_ids % 1 == 0).all():
        raise ValueError("Movie IDs in the movies file must be integers.")
    movies["movie_id"] = movie_ids.astype(int)

    if ratings.duplicated(["user_id", "movie_id"]).any():
        raise ValueError("The ratings file contains duplicate user/movie pairs.")
    if movies["movie_id"].duplicated().any():
        raise ValueError("The movies file contains duplicate movie IDs.")
    if not ratings["rating"].between(RATING_MIN, RATING_MAX).all():
        raise ValueError("Ratings must be within the project's 0.5-to-5 scale.")
    missing_movies = set(ratings["movie_id"]) - set(movies["movie_id"])
    if missing_movies:
        raise ValueError(
            f"{len(missing_movies)} rated movie IDs are absent from the catalogue."
        )

    return ratings.sort_values(["user_id", "movie_id"]).reset_index(drop=True)


def make_split(
    ratings: pd.DataFrame, test_fraction: float = TEST_FRACTION, seed: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Make a seeded user-stratified split with the requested total test size."""
    rng = random.Random(seed)
    train_rows: list[dict[str, int | float]] = []
    test_rows: list[dict[str, int | float]] = []
    strata = []

    for user_id, group in ratings.groupby("user_id", sort=True):
        rows = group.to_dict("records")
        rng.shuffle(rows)
        if len(rows) < 2:
            train_rows.extend(rows)
            continue
        exact_n_test = len(rows) * test_fraction
        n_test = max(1, min(len(rows) - 1, math.floor(exact_n_test)))
        strata.append(
            {
                "user_id": int(user_id),
                "rows": rows,
                "n_test": n_test,
                "remainder": exact_n_test - math.floor(exact_n_test),
                "tie_breaker": rng.random(),
            }
        )

    target_test_count = math.floor(len(ratings) * test_fraction + 0.5)
    remaining = target_test_count - sum(stratum["n_test"] for stratum in strata)
    allocation_order = sorted(
        strata,
        key=lambda stratum: (
            -stratum["remainder"],
            stratum["tie_breaker"],
            stratum["user_id"],
        ),
    )
    for stratum in allocation_order:
        if remaining == 0:
            break
        if stratum["n_test"] < len(stratum["rows"]) - 1:
            stratum["n_test"] += 1
            remaining -= 1
    if remaining:
        raise ValueError("Could not allocate the requested held-out rating count.")

    for stratum in strata:
        n_test = stratum["n_test"]
        test_rows.extend(stratum["rows"][:n_test])
        train_rows.extend(stratum["rows"][n_test:])

    train = pd.DataFrame(train_rows, columns=ratings.columns)
    test = pd.DataFrame(test_rows, columns=ratings.columns)
    return train, test


class TrainingModel:
    """Train-only user means, rating indexes, and pairwise similarity scores."""

    def __init__(self, train: pd.DataFrame, min_common: int = MIN_COMMON) -> None:
        self.user_items: dict[int, dict[int, float]] = {}
        self.item_users: dict[int, list[tuple[int, float]]] = {}
        for row in train.itertuples(index=False):
            user_id = int(row.user_id)
            movie_id = int(row.movie_id)
            rating = float(row.rating)
            self.user_items.setdefault(user_id, {})[movie_id] = rating
            self.item_users.setdefault(movie_id, []).append((user_id, rating))

        self.user_means = {
            user_id: sum(items.values()) / len(items)
            for user_id, items in self.user_items.items()
        }
        self.global_mean = float(train["rating"].mean())
        self.cosine: dict[tuple[int, int], float] = {}
        self.euclidean: dict[tuple[int, int], float] = {}
        self._build_similarities(min_common)

    def _build_similarities(self, min_common: int) -> None:
        user_ids = sorted(self.user_items)
        movie_sets = {
            user_id: set(self.user_items[user_id]) for user_id in user_ids
        }

        for index, user_a in enumerate(user_ids):
            items_a = self.user_items[user_a]
            mean_a = self.user_means[user_a]
            for user_b in user_ids[index + 1 :]:
                common = sorted(movie_sets[user_a] & movie_sets[user_b])
                if len(common) < min_common:
                    continue

                centered_a = [items_a[movie_id] - mean_a for movie_id in common]
                centered_b = [
                    self.user_items[user_b][movie_id] - self.user_means[user_b]
                    for movie_id in common
                ]
                norm_a = math.sqrt(sum(value * value for value in centered_a))
                norm_b = math.sqrt(sum(value * value for value in centered_b))
                if norm_a and norm_b:
                    cosine = sum(
                        a * b for a, b in zip(centered_a, centered_b)
                    ) / (norm_a * norm_b)
                    if cosine != 0.0:
                        self.cosine[(user_a, user_b)] = cosine
                        self.cosine[(user_b, user_a)] = cosine

                distance = math.sqrt(
                    sum(
                        (a - b) ** 2
                        for a, b in zip(centered_a, centered_b)
                    )
                )
                distance_similarity = 1.0 / (1.0 + distance)
                self.euclidean[(user_a, user_b)] = distance_similarity
                self.euclidean[(user_b, user_a)] = distance_similarity

    def predict(
        self,
        user_id: int,
        movie_id: int,
        similarities: dict[tuple[int, int], float],
        k: int,
    ) -> float | None:
        """Predict from the top-k nonzero-similarity training raters of a movie."""
        user_mean = self.user_means.get(user_id)
        if user_mean is None:
            return None

        neighbors = []
        for neighbor_id, neighbor_rating in self.item_users.get(movie_id, []):
            if neighbor_id == user_id:
                continue
            similarity = similarities.get((user_id, neighbor_id), 0.0)
            if similarity != 0.0:
                neighbors.append((neighbor_id, neighbor_rating, similarity))
        neighbors.sort(key=lambda row: (-row[2], row[0]))
        neighbors = neighbors[:k]

        denominator = sum(abs(similarity) for _, _, similarity in neighbors)
        if denominator == 0.0:
            return None
        numerator = sum(
            similarity * (rating - self.user_means[neighbor_id])
            for neighbor_id, rating, similarity in neighbors
        )
        prediction = user_mean + numerator / denominator
        return max(RATING_MIN, min(RATING_MAX, prediction))


def score_predictions(
    test: pd.DataFrame, predict: Callable[[int, int], float | None]
) -> dict[str, float | int | None]:
    """Score only successful predictions; coverage uses the full test size."""
    squared_errors = 0.0
    absolute_errors = 0.0
    successful = 0

    for row in test.itertuples(index=False):
        prediction = predict(int(row.user_id), int(row.movie_id))
        if prediction is None:
            continue
        error = float(row.rating) - prediction
        squared_errors += error * error
        absolute_errors += abs(error)
        successful += 1

    total = len(test)
    return {
        "predictions": successful,
        "coverage": 100.0 * successful / total if total else 0.0,
        "rmse": math.sqrt(squared_errors / successful) if successful else None,
        "mae": absolute_errors / successful if successful else None,
    }


def run_evaluation(
    ratings: pd.DataFrame, seed: int = 42
) -> tuple[int, dict[str, dict[str, float | int | None]], dict[int, dict[str, float | int | None]]]:
    train, test = make_split(ratings, seed=seed)
    model = TrainingModel(train)

    global_result = score_predictions(
        test, lambda _user_id, _movie_id: model.global_mean
    )
    user_result = score_predictions(
        test, lambda user_id, _movie_id: model.user_means.get(user_id)
    )

    cosine_results = {
        k: score_predictions(
            test,
            lambda user_id, movie_id, neighbor_count=k: model.predict(
                user_id, movie_id, model.cosine, neighbor_count
            ),
        )
        for k in (5, 10, 20, 40)
    }
    euclidean_result = score_predictions(
        test,
        lambda user_id, movie_id: model.predict(
            user_id, movie_id, model.euclidean, NEIGHBOR_K
        ),
    )

    table_92 = {
        "Global mean baseline": global_result,
        "User mean baseline": user_result,
        "Cosine similarity (k=20)": cosine_results[20],
        "Euclidean distance similarity": euclidean_result,
    }
    return len(test), table_92, cosine_results


def fmt_metric(value: float | int | None, digits: int = 3) -> str:
    return "N/A" if value is None else f"{value:.{digits}f}"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Evaluate CineMatch methods on a seeded MovieTweetings holdout."
    )
    parser.add_argument("--seed", type=int, default=42, help="Split seed (default: 42)")
    args = parser.parse_args()

    ratings_path = DATA_DIR / "starter_ratings.csv.gz"
    movies_path = DATA_DIR / "starter_movies.csv"
    ratings = load_movietweetings(ratings_path, movies_path)
    test_count, table_92, cosine_results = run_evaluation(ratings, seed=args.seed)

    print("Dataset: bundled MovieTweetings starter sample")
    print(
        f"Ratings: {len(ratings):,} | users: {ratings.user_id.nunique():,} | "
        f"rated movies: {ratings.movie_id.nunique():,}"
    )
    print(
        f"Split: user-stratified {1.0 - TEST_FRACTION:.0%} train / "
        f"{TEST_FRACTION:.0%} test, "
        f"seed={args.seed}, min_common={MIN_COMMON}"
    )
    print(f"Ratings file: {ratings_path}")
    print(f"Movies file: {movies_path}")
    print(f"Total held-out test ratings: {test_count:,}")
    print()
    print("Table 9.2 - Error on the held-out set")
    print(f"{'Method':42} {'RMSE':>8} {'MAE':>8} {'Coverage':>10} {'Predictions':>12}")
    for method, result in table_92.items():
        print(
            f"{method:42} "
            f"{fmt_metric(result['rmse']):>8} "
            f"{fmt_metric(result['mae']):>8} "
            f"{result['coverage']:9.2f}% "
            f"{result['predictions']:12,}"
        )
    print()
    print("Table 9.3 - Effect of k (cosine similarity)")
    print("k       " + "".join(f"{k:>12}" for k in cosine_results))
    print(
        "RMSE    "
        + "".join(
            f"{fmt_metric(result['rmse']):>12}" for result in cosine_results.values()
        )
    )
    print("Successful predictions / coverage:")
    print(
        "        "
        + " | ".join(
            f"k={k}: {result['predictions']:,} / {result['coverage']:.2f}%"
            for k, result in cosine_results.items()
        )
    )
    print(
        f"Euclidean k={NEIGHBOR_K} successful predictions / coverage: "
        f"{table_92['Euclidean distance similarity']['predictions']:,} / "
        f"{table_92['Euclidean distance similarity']['coverage']:.2f}%"
    )
    print(
        "Coverage = successful predictions divided by all held-out ratings. "
        "Unpredictable collaborative-filtering cases are not scored for RMSE/MAE."
    )


if __name__ == "__main__":
    main()
