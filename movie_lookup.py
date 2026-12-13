"""Small, key-free lookup adapter for IMDb's title suggestion endpoint."""

from __future__ import annotations

import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


class MovieCatalogUnavailable(RuntimeError):
    """Raised when the online movie catalog cannot be reached or parsed."""


def parse_movie_suggestions(payload: dict) -> list[dict]:
    """Keep verified IMDb title entries that represent films or TV movies."""
    allowed_kinds = {"feature", "movie", "tv movie", "tvmovie"}
    allowed_qids = {"movie", "tvmovie"}
    results: list[dict] = []
    seen: set[tuple[str, int | None]] = set()

    for item in payload.get("d", []):
        if not isinstance(item, dict):
            continue
        title = str(item.get("l", "")).strip()
        imdb_id = str(item.get("id", "")).strip()
        kind = str(item.get("q", "")).strip().lower().replace("_", " ")
        qid = str(item.get("qid", "")).strip().lower()
        if not title or not imdb_id.startswith("tt"):
            continue
        if qid and qid not in allowed_qids:
            continue
        if not qid and kind not in allowed_kinds:
            continue

        raw_year = item.get("y")
        try:
            year = int(raw_year) if raw_year else None
        except (TypeError, ValueError):
            year = None
        if not qid and year is None:
            continue
        if year is not None and not 1888 <= year <= 2100:
            continue

        identity = (title.casefold(), year)
        if identity in seen:
            continue
        seen.add(identity)
        results.append({"id": imdb_id, "title": title, "year": year, "kind": kind})
        if len(results) == 8:
            break
    return results


def search_movies(query: str, timeout: float = 4.0) -> list[dict]:
    """Search IMDb suggestions; callers should only save a selected result."""
    cleaned = query.strip()
    if len(cleaned) < 2:
        return []

    encoded_query = quote(cleaned.lower(), safe="")
    url = f"https://v3.sg.media-imdb.com/suggestion/titles/x/{encoded_query}.json"
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "ReelShelfMovieCollection/1.0",
        },
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
        raise MovieCatalogUnavailable("Could not reach the movie catalog.") from error
    if not isinstance(payload, dict):
        raise MovieCatalogUnavailable("The movie catalog returned an unexpected response.")
    return parse_movie_suggestions(payload)


def parse_movie_details(payload: dict, fallback_year: int | None = None) -> dict:
    """Extract release year and a supported primary genre from movie metadata."""
    meta = payload.get("meta") if isinstance(payload, dict) else None
    if not isinstance(meta, dict) or meta.get("type") not in (None, "movie"):
        raise MovieCatalogUnavailable("No movie details were returned for that title.")

    year = None
    for candidate in (meta.get("year"), meta.get("releaseInfo"), meta.get("released")):
        match = re.match(r"\s*(\d{4})", str(candidate or ""))
        if match:
            parsed = int(match.group(1))
            if 1888 <= parsed <= 2100:
                year = parsed
                break

    raw_genres = meta.get("genres") or meta.get("genre") or []
    if isinstance(raw_genres, str):
        raw_genres = [part.strip() for part in raw_genres.split(",") if part.strip()]
    if not isinstance(raw_genres, list):
        raw_genres = []

    aliases = {
        "sci-fi": "Science Fiction",
        "scifi": "Science Fiction",
        "science-fiction": "Science Fiction",
        "science fiction": "Science Fiction",
    }
    genre_options = {
        "action", "comedy", "drama", "thriller", "science fiction", "adventure",
        "animation", "documentary", "fantasy", "horror", "romance",
    }
    selected_genre = "Other"
    for raw_genre in raw_genres:
        label = str(raw_genre).strip()
        normalized = label.casefold()
        if normalized in aliases:
            selected_genre = aliases[normalized]
            break
        if normalized in genre_options:
            selected_genre = label.title()
            break

    return {
        "year": year or fallback_year,
        "genre": selected_genre,
        "source_genres": [str(value) for value in raw_genres if str(value).strip()],
    }


def fetch_movie_details(imdb_id: str, fallback_year: int | None = None, timeout: float = 4.0) -> dict:
    """Fetch genre/year metadata keyed by the selected IMDb title ID."""
    if not imdb_id.startswith("tt"):
        raise MovieCatalogUnavailable("A verified IMDb title ID is required.")
    url = f"https://v3-cinemeta.strem.io/meta/movie/{quote(imdb_id, safe='')}.json"
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "ReelShelfMovieCollection/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.load(response)
    except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
        raise MovieCatalogUnavailable("Could not load movie details.") from error
    if not isinstance(payload, dict):
        raise MovieCatalogUnavailable("The movie catalog returned an unexpected response.")
    return parse_movie_details(payload, fallback_year=fallback_year)
