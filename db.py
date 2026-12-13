"""SQLite persistence and queries for Movie Collection Manager."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent / "movies.db"


def get_connection() -> sqlite3.Connection:
    """Return a connection with rows addressable by column name."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create the required movie table and remove the retired poster sidecar."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS movies (
                movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_name TEXT NOT NULL CHECK (length(trim(movie_name)) > 0),
                genre TEXT NOT NULL CHECK (length(trim(genre)) > 0),
                rating REAL NOT NULL CHECK (rating >= 0 AND rating <= 10),
                release_year INTEGER NOT NULL CHECK (release_year >= 1888 AND release_year <= 2100)
            )
            """
        )
        connection.execute("DROP TABLE IF EXISTS movie_artwork")


def add_movie(
    movie_name: str,
    genre: str,
    rating: float,
    release_year: int,
) -> int:
    """Insert a movie record."""
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO movies (movie_name, genre, rating, release_year) VALUES (?, ?, ?, ?)",
            (movie_name.strip(), genre, float(rating), int(release_year)),
        )
        return int(cursor.lastrowid)


def get_movies(search: str = "", genre: str = "All genres", sort_by: str = "Newest added") -> list[dict[str, Any]]:
    """Fetch movies using safe, parameterized filters and a fixed sort map."""
    clauses: list[str] = []
    values: list[Any] = []
    if search.strip():
        clauses.append("movie_name LIKE ? COLLATE NOCASE")
        values.append(f"%{search.strip()}%")
    if genre != "All genres":
        clauses.append("genre = ?")
        values.append(genre)
    order = {
        "Newest added": "movie_id DESC",
        "Title A–Z": "movie_name COLLATE NOCASE ASC",
        "Highest rating": "rating DESC, movie_name COLLATE NOCASE ASC",
        "Release year": "release_year DESC, movie_name COLLATE NOCASE ASC",
    }[sort_by]
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with get_connection() as connection:
        rows = connection.execute(
            f"SELECT movie_id, movie_name, genre, rating, release_year FROM movies {where} ORDER BY {order}",
            values,
        ).fetchall()
    return [dict(row) for row in rows]


def get_overview() -> dict[str, Any]:
    """Return collection-level counts and rating statistics."""
    with get_connection() as connection:
        row = connection.execute(
            "SELECT COUNT(*) AS movie_count, AVG(rating) AS average_rating, COUNT(DISTINCT genre) AS genre_count FROM movies"
        ).fetchone()
        highest = connection.execute(
            "SELECT movie_id, movie_name, genre, rating, release_year FROM movies WHERE rating = (SELECT MAX(rating) FROM movies) ORDER BY movie_name COLLATE NOCASE"
        ).fetchall()
    return {**dict(row), "highest_rated": [dict(item) for item in highest]}


def get_genre_summary() -> list[dict[str, Any]]:
    """Return count and rating statistics grouped by genre."""
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT genre, COUNT(*) AS movie_count, ROUND(AVG(rating), 2) AS average_rating,
                   MAX(rating) AS top_rating
            FROM movies
            GROUP BY genre
            ORDER BY movie_count DESC, genre COLLATE NOCASE ASC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def delete_movie(movie_id: int) -> None:
    """Delete one movie by its primary key."""
    with get_connection() as connection:
        connection.execute("DELETE FROM movies WHERE movie_id = ?", (movie_id,))


initialize_database()
