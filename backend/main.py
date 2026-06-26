"""
FastAPI application entry point for the Movie Recommendation System.

Run from the backend/ directory:
    uvicorn main:app --reload

API Endpoints:
    GET /             - Health check
    GET /search       - Search movies by title
    GET /movie/{id}   - Get movie details
    GET /recommend/{id} - Get hybrid recommendations
    GET /docs         - Interactive API documentation (Swagger UI)
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import search, movies, recommendations


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create all database tables on application startup."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Movie Recommendation System",
    description=(
        "A hybrid recommendation engine combining Content-Based Filtering "
        "(TF-IDF cosine similarity) and Collaborative Filtering (Surprise SVD) "
        "on the MovieLens Latest Small dataset."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# Allow the Vite dev server to make cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(search.router, tags=["Search"])
app.include_router(movies.router, tags=["Movies"])
app.include_router(recommendations.router, tags=["Recommendations"])


@app.get("/", tags=["Health"])
async def root():
    """Health check endpoint."""
    return {
        "status": "running",
        "message": "Movie Recommendation System API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "search": "/search?query=<title>",
            "movie_detail": "/movie/{id}",
            "recommendations": "/recommend/{id}",
        },
    }
