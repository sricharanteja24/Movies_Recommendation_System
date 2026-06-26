"""
Pydantic schemas for API request/response validation and serialization.
"""

from pydantic import BaseModel
from typing import Optional, List


class MovieCardOut(BaseModel):
    """Compact movie representation used in search results and recommendation grids."""

    id: int
    movielens_id: int
    tmdb_id: Optional[int] = None
    title: str
    poster_path: Optional[str] = None
    release_year: Optional[int] = None
    vote_average: float = 0.0
    genres: List[str] = []

    model_config = {"from_attributes": True}


class MovieDetailOut(BaseModel):
    """Full movie representation used on the Movie Detail page."""

    id: int
    movielens_id: int
    tmdb_id: Optional[int] = None
    title: str
    overview: Optional[str] = None
    poster_path: Optional[str] = None
    release_year: Optional[int] = None
    vote_average: float = 0.0
    genres: List[str] = []

    model_config = {"from_attributes": True}


class SearchResponse(BaseModel):
    """Response schema for the /search endpoint."""

    results: List[MovieCardOut]
    total: int


class RecommendationResponse(BaseModel):
    """Response schema for the /recommend/{id} endpoint."""

    movie_id: int
    recommendations: List[MovieCardOut]
