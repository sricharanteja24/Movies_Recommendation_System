"""
Recommendations router — GET /recommend/{movie_id}

Calls the hybrid ML engine (Content-Based + Collaborative Filtering)
and returns the top-N recommended movies.
"""

import os
import sys

# Add the project root to sys.path so the ml package can be imported
_project_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, _project_root)

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
import crud

router = APIRouter()


def _get_hybrid_fn():
    """Lazily import the hybrid recommendation function to allow the app to start
    even before models are trained (train.py hasn't been run yet)."""
    try:
        from ml.hybrid import get_hybrid_recommendations
        return get_hybrid_recommendations
    except ImportError as exc:
        raise RuntimeError(
            "Could not import the ML module. "
            "Make sure you are running uvicorn from the backend/ directory "
            "and have run `python ml/train.py` from the project root."
        ) from exc


@router.get("/recommend/{movie_id}")
async def get_recommendations(
    movie_id: int,
    n: int = Query(10, ge=1, le=20, description="Number of recommendations"),
    db: Session = Depends(get_db),
):
    """
    Get hybrid movie recommendations for a given movie.

    Combines:
    - **Content-Based Filtering** (TF-IDF cosine similarity on genres + overview)
    - **Collaborative Filtering** (Surprise SVD latent factor similarity)

    The hybrid engine weights content-based at 60% and collaborative at 40%.

    **Requires:** `python ml/train.py` to have been run first.
    """
    movie = crud.get_movie_by_id(db, movie_id)
    if movie is None:
        raise HTTPException(
            status_code=404,
            detail=f"Movie with id {movie_id} not found.",
        )

    try:
        get_hybrid_recommendations = _get_hybrid_fn()
        recommended_movielens_ids = get_hybrid_recommendations(movie.movielens_id, n=n)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Recommendation models not found. "
                "Please run `python ml/train.py` from the project root first."
            ),
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Recommendation engine error: {str(exc)}",
        ) from exc

    recommendations = crud.get_movies_by_movielens_ids(db, recommended_movielens_ids)

    return {
        "movie_id": movie_id,
        "recommendations": recommendations,
    }
