"""
Search router — GET /search?query=

Supports partial, case-insensitive movie title search.
Results are sorted by vote_average (highest first).
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session

from database import get_db
import crud

router = APIRouter()


@router.get("/search")
async def search_movies(
    query: str = Query(..., min_length=1, description="Movie title search string"),
    limit: int = Query(20, ge=1, le=50, description="Max results to return"),
    db: Session = Depends(get_db),
):
    """
    Search for movies by title.

    Supports partial, case-insensitive matching.

    **Examples:**
    - `/search?query=bat` returns Batman, The Batman, Batman Begins, etc.
    - `/search?query=interstellar` returns Interstellar.
    - `/search?query=dark knight` returns The Dark Knight.
    """
    stripped = query.strip()
    if not stripped:
        raise HTTPException(status_code=400, detail="Query cannot be empty or whitespace.")

    results = crud.search_movies(db, stripped, limit=limit)
    return {"results": results, "total": len(results)}
