"""
Database query (CRUD) functions.

All business logic for reading from the SQLite database lives here,
keeping the routers thin and focused on HTTP concerns.
"""

from sqlalchemy.orm import Session
from typing import List, Optional

from models import Movie
from schemas import MovieCardOut, MovieDetailOut


def _extract_genres(movie: Movie) -> List[str]:
    """Extract genre names from a movie's joined MovieGenre relationships."""
    return [mg.genre.name for mg in movie.genres if mg.genre]


def _to_card(movie: Movie) -> MovieCardOut:
    """Convert a Movie ORM instance to a MovieCardOut schema."""
    return MovieCardOut(
        id=movie.id,
        movielens_id=movie.movielens_id,
        tmdb_id=movie.tmdb_id,
        title=movie.title,
        poster_path=movie.poster_path,
        release_year=movie.release_year,
        vote_average=round(movie.vote_average or 0.0, 1),
        genres=_extract_genres(movie),
    )


def _to_detail(movie: Movie) -> MovieDetailOut:
    """Convert a Movie ORM instance to a MovieDetailOut schema."""
    return MovieDetailOut(
        id=movie.id,
        movielens_id=movie.movielens_id,
        tmdb_id=movie.tmdb_id,
        title=movie.title,
        overview=movie.overview,
        poster_path=movie.poster_path,
        release_year=movie.release_year,
        vote_average=round(movie.vote_average or 0.0, 1),
        genres=_extract_genres(movie),
    )


def search_movies(db: Session, query: str, limit: int = 20) -> List[MovieCardOut]:
    """
    Search movies by title using case-insensitive partial matching.

    Results are ordered by vote_average descending so that popular movies
    appear first when multiple titles match the query.

    Args:
        db: SQLAlchemy database session.
        query: Search string (partial match, case-insensitive).
        limit: Maximum number of results to return.

    Returns:
        List of MovieCardOut instances.
    """
    movies = (
        db.query(Movie)
        .filter(Movie.title.ilike(f"%{query}%"))
        .order_by(Movie.vote_average.desc())
        .limit(limit)
        .all()
    )
    return [_to_card(m) for m in movies]


def get_movie_by_id(db: Session, movie_id: int) -> Optional[MovieDetailOut]:
    """
    Retrieve full movie details by primary key.

    Args:
        db: SQLAlchemy database session.
        movie_id: The Movie table primary key (not the MovieLens ID).

    Returns:
        MovieDetailOut instance, or None if not found.
    """
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if movie is None:
        return None
    return _to_detail(movie)


def get_movies_by_movielens_ids(db: Session, movielens_ids: List[int]) -> List[MovieCardOut]:
    """
    Retrieve multiple movies by their MovieLens IDs, preserving recommendation order.

    Args:
        db: SQLAlchemy database session.
        movielens_ids: Ordered list of MovieLens IDs from the recommendation engine.

    Returns:
        List of MovieCardOut instances in the same order as movielens_ids.
    """
    if not movielens_ids:
        return []

    movies = db.query(Movie).filter(Movie.movielens_id.in_(movielens_ids)).all()
    id_to_movie = {m.movielens_id: _to_card(m) for m in movies}

    # Preserve the recommendation ranking order
    return [id_to_movie[mid] for mid in movielens_ids if mid in id_to_movie]
