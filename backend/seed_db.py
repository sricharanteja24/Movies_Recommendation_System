"""
Database Seeder for the Movie Recommendation System.

Downloads the MovieLens Latest Small dataset automatically (if not present),
then populates the SQLite database with movies, genres, and ratings.

Optionally fetches TMDB metadata (posters, overviews) if a TMDB API key
is provided in the .env file.

Usage:
    # Seed with MovieLens data only (fast, ~30 seconds)
    python backend/seed_db.py

    # Seed with TMDB metadata for the top 500 most-rated movies (~2 minutes)
    python backend/seed_db.py --with-tmdb --tmdb-limit 500

    # Seed with TMDB metadata for ALL movies (very slow, ~30+ minutes)
    python backend/seed_db.py --with-tmdb --tmdb-limit 9999

Environment Variables:
    TMDB_API_KEY  - Required only when using --with-tmdb flag.
                    Get a free key at: https://www.themoviedb.org/settings/api
"""

import argparse
import os
import re
import sys
import time
import zipfile

import pandas as pd
import requests
from dotenv import load_dotenv
from sqlalchemy.orm import Session

# Allow imports from backend/
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env"))

from database import engine, SessionLocal, Base
from models import Movie, Genre, MovieGenre, Rating

# ─── Constants ───────────────────────────────────────────────────────────────

MOVIELENS_URL = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
DATASET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "dataset")
MOVIELENS_DIR = os.path.join(DATASET_DIR, "ml-latest-small")
TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")


# ─── Helpers ─────────────────────────────────────────────────────────────────

def download_dataset() -> None:
    """Download and extract MovieLens Latest Small dataset if not present."""
    os.makedirs(DATASET_DIR, exist_ok=True)

    if os.path.isdir(MOVIELENS_DIR) and os.path.exists(os.path.join(MOVIELENS_DIR, "movies.csv")):
        print("✓ MovieLens dataset already present, skipping download.")
        return

    print("⬇  Downloading MovieLens Latest Small dataset (~3 MB)...")
    response = requests.get(MOVIELENS_URL, stream=True, timeout=60)
    response.raise_for_status()

    zip_path = os.path.join(DATASET_DIR, "ml-latest-small.zip")
    with open(zip_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    print("📦 Extracting dataset...")
    with zipfile.ZipFile(zip_path, "r") as z:
        z.extractall(DATASET_DIR)

    os.remove(zip_path)
    print("✓ Dataset ready.")


def extract_year(title: str) -> int | None:
    """Extract the 4-digit year from a MovieLens title like 'Toy Story (1995)'."""
    match = re.search(r"\((\d{4})\)\s*$", title.strip())
    return int(match.group(1)) if match else None


def clean_title(title: str) -> str:
    """Strip the year suffix from a MovieLens title."""
    return re.sub(r"\s*\(\d{4}\)\s*$", "", title.strip())


def fetch_tmdb(tmdb_id: int) -> dict:
    """
    Fetch movie metadata from TMDB API.

    Returns a dict with keys: overview, poster_path, vote_average, release_year.
    Returns an empty dict on any error.
    """
    if not TMDB_API_KEY or not tmdb_id:
        return {}
    try:
        resp = requests.get(
            f"{TMDB_BASE_URL}/movie/{tmdb_id}",
            params={"api_key": TMDB_API_KEY, "language": "en-US"},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            year = None
            release_date = data.get("release_date", "")
            if release_date and len(release_date) >= 4:
                try:
                    year = int(release_date[:4])
                except ValueError:
                    pass
            return {
                "overview": data.get("overview") or None,
                "poster_path": data.get("poster_path") or None,
                "vote_average": float(data.get("vote_average") or 0.0),
                "release_year": year,
            }
    except Exception:
        pass
    return {}


# ─── Main Seeder ─────────────────────────────────────────────────────────────

def seed(with_tmdb: bool = False, tmdb_limit: int = 500) -> None:
    print("\n🎬  Movie Recommendation System — Database Seeder")
    print("=" * 55)

    # 1. Download dataset
    download_dataset()

    # 2. Drop and recreate all tables (fresh seed)
    print("\n🗑  Dropping existing tables and recreating schema...")
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("✓ Schema ready.")

    # 3. Load CSVs
    movies_csv = os.path.join(MOVIELENS_DIR, "movies.csv")
    ratings_csv = os.path.join(MOVIELENS_DIR, "ratings.csv")
    links_csv = os.path.join(MOVIELENS_DIR, "links.csv")

    movies_df = pd.read_csv(movies_csv)
    ratings_df = pd.read_csv(ratings_csv)
    links_df = pd.read_csv(links_csv)

    print(f"\n✓ Loaded {len(movies_df):,} movies")
    print(f"✓ Loaded {len(ratings_df):,} ratings")

    # 4. Compute average rating and rating count per movie
    rating_stats = ratings_df.groupby("movieId")["rating"].agg(["mean", "count"])
    avg_ratings = rating_stats["mean"].round(2)
    rating_counts = rating_stats["count"]

    # 5. Build tmdbId lookup
    links_df["tmdbId"] = pd.to_numeric(links_df["tmdbId"], errors="coerce")
    movie_tmdb_map: dict[int, int | None] = {}
    for _, row in links_df.iterrows():
        ml_id = int(row["movieId"])
        tid = row["tmdbId"]
        movie_tmdb_map[ml_id] = int(tid) if not pd.isna(tid) else None

    db: Session = SessionLocal()

    try:
        # 6. Seed genres
        print("\n🏷  Seeding genres...")
        all_genre_names: set[str] = set()
        for genres_str in movies_df["genres"]:
            if genres_str and genres_str != "(no genres listed)":
                for g in genres_str.split("|"):
                    all_genre_names.add(g.strip())

        genre_map: dict[str, Genre] = {}
        for name in sorted(all_genre_names):
            g = Genre(name=name)
            db.add(g)
            genre_map[name] = g
        db.flush()
        print(f"✓ {len(genre_map)} genres seeded.")

        # 7. Determine which movies get TMDB fetch
        tmdb_fetch_set: set[int] = set()
        if with_tmdb and TMDB_API_KEY:
            # Pick top movies by (avg_rating * rating_count) — most popular and well-rated
            movies_df["popularity_score"] = movies_df["movieId"].map(
                lambda mid: (avg_ratings.get(mid, 0) * rating_counts.get(mid, 0))
            )
            top_movies = movies_df.nlargest(tmdb_limit, "popularity_score")
            tmdb_fetch_set = set(top_movies["movieId"].tolist())
            print(f"\n🌐 TMDB fetch enabled for top {len(tmdb_fetch_set)} movies.")
        elif with_tmdb and not TMDB_API_KEY:
            print("\n⚠  --with-tmdb flag set but TMDB_API_KEY not found in .env. Skipping TMDB fetch.")

        # 8. Seed movies
        print(f"\n🎥  Seeding {len(movies_df):,} movies...")
        movie_obj_map: dict[int, Movie] = {}
        total = len(movies_df)

        for idx, row in movies_df.iterrows():
            ml_id = int(row["movieId"])
            raw_title = str(row["title"])
            genres_str = str(row["genres"])

            year = extract_year(raw_title)
            title = clean_title(raw_title)
            tmdb_id = movie_tmdb_map.get(ml_id)
            avg_rating = float(avg_ratings.get(ml_id, 0.0))

            overview = None
            poster_path = None
            vote_avg = avg_rating

            # TMDB fetch (only for selected movies)
            if ml_id in tmdb_fetch_set and tmdb_id:
                tmdb_data = fetch_tmdb(tmdb_id)
                if tmdb_data:
                    overview = tmdb_data.get("overview")
                    poster_path = tmdb_data.get("poster_path")
                    if tmdb_data.get("vote_average"):
                        vote_avg = tmdb_data["vote_average"]
                    if tmdb_data.get("release_year"):
                        year = tmdb_data["release_year"]
                time.sleep(0.1)  # Respect TMDB rate limit (40 req / 10s)

            movie = Movie(
                movielens_id=ml_id,
                tmdb_id=tmdb_id,
                title=title,
                overview=overview,
                poster_path=poster_path,
                release_year=year,
                vote_average=round(vote_avg, 2),
                genres_str=(genres_str if genres_str != "(no genres listed)" else None),
            )
            db.add(movie)
            db.flush()

            # Genre associations
            if genres_str and genres_str != "(no genres listed)":
                for genre_name in genres_str.split("|"):
                    genre_name = genre_name.strip()
                    if genre_name in genre_map:
                        db.add(MovieGenre(movie_id=movie.id, genre_id=genre_map[genre_name].id))

            movie_obj_map[ml_id] = movie

            if (idx + 1) % 1000 == 0:
                db.flush()
                pct = (idx + 1) / total * 100
                print(f"  {idx + 1:,}/{total:,} ({pct:.0f}%) movies processed...")

        db.flush()
        print(f"✓ {len(movie_obj_map):,} movies seeded.")

        # 9. Seed ratings
        print(f"\n⭐  Seeding {len(ratings_df):,} ratings...")
        batch_size = 2000
        rating_count = 0

        for start in range(0, len(ratings_df), batch_size):
            batch = ratings_df.iloc[start : start + batch_size]
            for _, rrow in batch.iterrows():
                ml_id = int(rrow["movieId"])
                if ml_id in movie_obj_map:
                    db.add(
                        Rating(
                            user_id=int(rrow["userId"]),
                            movie_id=movie_obj_map[ml_id].id,
                            rating=float(rrow["rating"]),
                        )
                    )
                    rating_count += 1
            db.flush()

        db.commit()

        # 10. Summary
        print(f"✓ {rating_count:,} ratings seeded.")
        print("\n" + "=" * 55)
        print("✅  Database seeding complete!")
        print(f"   Movies  : {len(movie_obj_map):,}")
        print(f"   Genres  : {len(genre_map):,}")
        print(f"   Ratings : {rating_count:,}")
        if not (with_tmdb and TMDB_API_KEY):
            print("\n💡 Tip: Add your TMDB_API_KEY to .env and run:")
            print("   python backend/seed_db.py --with-tmdb --tmdb-limit 500")
            print("   This fetches movie posters and overviews for the top 500 movies.")
        print("=" * 55)

    except Exception as exc:
        db.rollback()
        print(f"\n❌ Seeding failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Seed the SQLite database with MovieLens data."
    )
    parser.add_argument(
        "--with-tmdb",
        action="store_true",
        help="Fetch poster, overview, and ratings from TMDB (requires TMDB_API_KEY in .env).",
    )
    parser.add_argument(
        "--tmdb-limit",
        type=int,
        default=500,
        metavar="N",
        help="Maximum number of movies to fetch from TMDB (default: 500).",
    )
    args = parser.parse_args()
    seed(with_tmdb=args.with_tmdb, tmdb_limit=args.tmdb_limit)
