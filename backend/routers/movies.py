"""
Movies router — GET /movie/{movie_id}

Returns full movie details for the Movie Detail page.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import crud

router = APIRouter()


@router.get("/movie/{movie_id}")
async def get_movie(movie_id: int, db: Session = Depends(get_db)):
    """
    Retrieve full details for a specific movie.

    Returns poster path, title, overview, genres, release year, and average rating.

    Args:
        movie_id: The database primary key of the movie.
    """
    movie = crud.get_movie_by_id(db, movie_id)
    if movie is None:
        raise HTTPException(
            status_code=404,
            detail=f"Movie with id {movie_id} not found.",
        )
    return movie
