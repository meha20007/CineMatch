import json

import pandas as pd

from utils import posters


class FakeResponse:
    def __init__(self, body, content_type):
        self.body = body
        self.headers = {"Content-Type": content_type}

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.body


def test_downloads_matching_high_resolution_poster(tmp_path, monkeypatch):
    calls = []

    def fake_urlopen(request, timeout):
        calls.append(request.full_url)
        if "search/movie" in request.full_url:
            return FakeResponse(json.dumps({"results": [{
                "title": "Arrival", "release_date": "2016-09-01", "poster_path": "/arrival.jpg",
            }]}).encode(), "application/json")
        return FakeResponse(b"poster image", "image/jpeg")

    monkeypatch.setattr(posters, "urlopen", fake_urlopen)
    movies = pd.DataFrame([{"movie_id": 11, "title": "Arrival (2016)"}])
    result = posters.download_tmdb_posters(movies, "token", tmp_path)

    assert result == {"downloaded": 1, "skipped": 0, "not_found": []}
    assert (tmp_path / "11.jpg").read_bytes() == b"poster image"
    assert "w780/arrival.jpg" in calls[1]


def test_skips_search_result_for_different_year(tmp_path, monkeypatch):
    def fake_urlopen(_request, timeout):
        return FakeResponse(json.dumps({"results": [{
            "title": "Arrival", "release_date": "2005-01-01", "poster_path": "/wrong-year.jpg",
        }]}).encode(), "application/json")

    monkeypatch.setattr(posters, "urlopen", fake_urlopen)
    movies = pd.DataFrame([{"movie_id": 11, "title": "Arrival (2016)"}])
    result = posters.download_tmdb_posters(movies, "token", tmp_path)

    assert result == {"downloaded": 0, "skipped": 0, "not_found": ["Arrival (2016)"]}
