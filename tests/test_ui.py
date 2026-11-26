import pandas as pd
from utils.data import demo_data
from utils.catalog import build_catalog, top_rated, trending, favourite_genres, genre_options
from math_engine.recommender import MovieRecommender
from ui import components as ui


def test_split_title_and_palette_is_stable():
    assert ui.split_title("Interstellar (2014)") == ("Interstellar", "2014")
    assert ui.split_title("No Year") == ("No Year", "")
    # A film keeps its colours wherever it appears in the grid.
    assert ui.genre_palette("Sci-Fi|Drama", 1) == ui.genre_palette("Sci-Fi|Drama", 99)


def test_poster_escapes_html_and_handles_missing_values():
    html = ui.poster_html("<script>alert(1)</script> (2000)", None, 2001, float("nan"))
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert 'class="cm-card-letter" aria-hidden="true">&lt;</div>' in html
    assert "cm-badge" not in html          # NaN rating -> no badge
    assert "\n" not in html                # single line, safe for markdown
    poster_html = ui.poster_html("Interstellar (2014)", "Sci-Fi", 1, poster="/poster.jpg")
    assert "cm-card" in poster_html and "linear-gradient" in poster_html
    assert 'class="cm-card-letter" aria-hidden="true">I</div>' in poster_html
    assert "<img" not in poster_html and "/poster.jpg" not in poster_html


def test_rank_and_rating_badges():
    html = ui.poster_html("Arrival (2016)", "Drama|Sci-Fi", 11, 4.64, rank=2)
    assert 'cm-rankpill">02<' in html and "★ 4.6" in html
    match_html = ui.poster_html("Arrival (2016)", "Drama", 11, 4.64, match=True)
    assert "cm-match-ring" in match_html and "93%" in match_html and "match" in match_html
    spot = ui.spotlight_html(1, "Arrival (2016)", "Drama|Sci-Fi", 11, 4.5, 8)
    assert "#1 Spotlight" in spot and "★ 4.5" in spot and "\n" not in spot
    assert "<img" not in spot and "--hero-poster" not in spot
    top = pd.DataFrame([{"movie_id": 1, "title": "A (2000)", "genres": "Drama", "avg_rating": 4.0}])
    top_html = ui.top_list_html(top)
    assert "cm-li-title" in top_html and "<img" not in top_html and "cm-li-thumb" not in top_html


def test_similarity_interpretation_and_gauge_bounds():
    assert ui.interpret_similarity(0.9) == "Nearly identical taste"
    assert ui.interpret_similarity(-0.9) == "Opposite tastes"
    assert "left:100.0%" in ui.gauge_html(5)     # clamped
    assert "left:0.0%" in ui.gauge_html(-5)


def test_compare_rows_and_histogram():
    rows = [{"title": "A", "a": 5, "b": 4, "agree": True}, {"title": "B", "a": 1, "b": 5, "agree": False}]
    html = ui.compare_rows_html(rows, "Viewer 1", "Viewer 2")
    assert "In sync" in html and "Diverge" in html
    assert ui.histogram_html(["a", "b"], [0, 0]).count("cm-hist-col") == 2   # no divide-by-zero


def test_catalog_helpers():
    users, movies, ratings = demo_data()
    cat = build_catalog(movies, ratings)
    assert {"avg_rating", "rating_count", "year"} <= set(cat.columns)
    assert len(trending(cat, 4)) == 4 and len(top_rated(cat, 3)) == 3
    assert "Sci-Fi" in genre_options(movies)
    assert favourite_genres(ratings, movies, 1)


def test_demo_data_gives_every_viewer_recommendations():
    users, movies, ratings = demo_data()
    model = MovieRecommender(ratings, movies)
    for uid in sorted(ratings.user_id.unique())[:15]:          # a sample keeps the test quick
        assert len(model.recommend(int(uid), 5)) >= 1
