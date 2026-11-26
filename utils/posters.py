"""Download high-resolution movie posters from TMDB for the active catalogue."""
import json
import re
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class TMDBPosterError(Exception):
    """A TMDB request failed or the API credentials were rejected."""


def _request(url, token):
    request = Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    })
    try:
        with urlopen(request, timeout=20) as response:
            return response.read(), response.headers.get("Content-Type", "")
    except HTTPError as exc:
        if exc.code in (401, 403):
            raise TMDBPosterError(
                "TMDB rejected the token. Use the API Read Access Token from your TMDB account settings."
            ) from exc
        raise TMDBPosterError(f"TMDB request failed with HTTP {exc.code}.") from exc
    except URLError as exc:
        raise TMDBPosterError(f"Could not reach TMDB: {exc.reason}") from exc


def _title_and_year(value):
    match = re.match(r"^(.*?)\s*\((\d{4})\)\s*$", str(value).strip())
    return (match.group(1), match.group(2)) if match else (str(value).strip(), "")


def _normalise_title(value):
    return re.sub(r"[^a-z0-9]", "", str(value).casefold())


def _find_poster_path(title, year, token):
    params = {"query": title, "include_adult": "false"}
    if year:
        params["year"] = year
    url = "https://api.themoviedb.org/3/search/movie?" + urlencode(params)
    body, _ = _request(url, token)
    try:
        results = json.loads(body).get("results", [])
    except (ValueError, AttributeError) as exc:
        raise TMDBPosterError("TMDB returned an invalid search response.") from exc

    exact_matches = [
        item for item in results
        if _normalise_title(item.get("title", "")) == _normalise_title(title)
        or _normalise_title(item.get("original_title", "")) == _normalise_title(title)
    ]
    if year:
        matching_year = [
            item for item in exact_matches
            if str(item.get("release_date", "")).startswith(year)
        ]
        exact_matches = matching_year
    return next((item["poster_path"] for item in exact_matches if item.get("poster_path")), None)


def download_tmdb_posters(movies, token, poster_dir, progress=None):
    """Download missing posters at TMDB w780 size; return download and miss counts."""
    token = (token or "").strip()
    if not token:
        raise TMDBPosterError("Enter your TMDB API Read Access Token to download posters.")

    poster_dir = Path(poster_dir)
    poster_dir.mkdir(parents=True, exist_ok=True)
    records = movies[["movie_id", "title"]].drop_duplicates("movie_id").to_dict("records")
    downloaded = skipped = 0
    not_found = []

    for index, movie in enumerate(records, start=1):
        movie_id = int(movie["movie_id"])
        destination = poster_dir / f"{movie_id}.jpg"
        if destination.is_file():
            skipped += 1
        else:
            title, year = _title_and_year(movie["title"])
            poster_path = _find_poster_path(title, year, token)
            if poster_path:
                url = f"https://image.tmdb.org/t/p/w780/{poster_path.lstrip('/')}"
                image, content_type = _request(url, token)
                if not content_type.lower().startswith("image/"):
                    raise TMDBPosterError(f"TMDB did not return an image for {title}.")
                destination.write_bytes(image)
                downloaded += 1
            else:
                not_found.append(str(movie["title"]))
        if progress:
            progress(index / max(1, len(records)))

    return {"downloaded": downloaded, "skipped": skipped, "not_found": not_found}
