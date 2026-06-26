"""
Model Training Script for the Movie Recommendation System.

Trains and saves the following models to the /models directory:

    Content-Based Filtering:
        models/tfidf_vectorizer.pkl  - Fitted TF-IDF vectorizer
        models/top_n_similar.pkl     - Precomputed top-20 similar movies per movie
        models/movies_df.pkl         - Movies DataFrame

    Collaborative Filtering (sklearn TruncatedSVD — Python 3.13 compatible):
        models/svd_model.pkl         - dict with item_factors + movie_ids

Usage:
    Run from the project root:
        python ml/train.py

Prerequisites:
    python backend/seed_db.py  (database must be populated first)
"""

import os
import sys
import time

import joblib
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy import text

# ─── Path Setup ──────────────────────────────────────────────────────────────

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKEND_DIR = os.path.join(PROJECT_ROOT, "backend")
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")

sys.path.insert(0, BACKEND_DIR)
os.makedirs(MODELS_DIR, exist_ok=True)

from database import SessionLocal  # noqa: E402


# ─── Content-Based Training ──────────────────────────────────────────────────

def build_content_features(db_session) -> pd.DataFrame:
    """
    Query the database and build a DataFrame with TF-IDF feature text.

    Feature text combines:
        - Genre names (pipe-separated in DB → space-separated for TF-IDF)
        - Movie overview (from TMDB if available)
        - Movie title words (helps franchise-level similarity)
    """
    rows = db_session.execute(
        text("SELECT movielens_id, title, genres_str, overview FROM movies")
    ).fetchall()

    records = []
    for row in rows:
        genres_text = (row.genres_str or "").replace("|", " ")
        overview_text = row.overview or ""
        title_words = row.title or ""
        combined = f"{genres_text} {overview_text} {title_words}".strip()
        records.append({
            "movieId": row.movielens_id,
            "title": row.title,
            "features": combined,
        })

    return pd.DataFrame(records)


def train_content_based(movies_df: pd.DataFrame) -> None:
    """
    Fit a TF-IDF vectorizer on movie features, compute pairwise cosine
    similarity in memory-efficient batches, and persist precomputed top-20.
    """
    print("\n📐 Training Content-Based Model (TF-IDF + Cosine Similarity)")
    t0 = time.time()

    tfidf = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=15000,
        min_df=1,
        sublinear_tf=True,
    )
    tfidf_matrix = tfidf.fit_transform(movies_df["features"])
    n_movies = tfidf_matrix.shape[0]
    print(f"   TF-IDF matrix shape: {tfidf_matrix.shape}")

    # Batch cosine similarity to avoid loading full n×n matrix into RAM
    print("   Computing cosine similarities in batches...")
    BATCH = 300
    TOP_K = 20

    top_n_similar: dict[int, list[int]] = {}

    for start in range(0, n_movies, BATCH):
        end = min(start + BATCH, n_movies)
        sim_block = cosine_similarity(tfidf_matrix[start:end], tfidf_matrix)

        for local_idx in range(sim_block.shape[0]):
            global_idx = start + local_idx
            movie_id = int(movies_df.iloc[global_idx]["movieId"])
            scores = sim_block[local_idx]

            ranked = np.argsort(scores)[::-1]
            top_indices = [i for i in ranked if i != global_idx][:TOP_K]
            top_n_similar[movie_id] = [int(movies_df.iloc[i]["movieId"]) for i in top_indices]

        pct = end / n_movies * 100
        print(f"   Progress: {end:,}/{n_movies:,} ({pct:.0f}%)", end="\r", flush=True)

    print()

    joblib.dump(tfidf, os.path.join(MODELS_DIR, "tfidf_vectorizer.pkl"))
    joblib.dump(top_n_similar, os.path.join(MODELS_DIR, "top_n_similar.pkl"))
    joblib.dump(movies_df, os.path.join(MODELS_DIR, "movies_df.pkl"))

    elapsed = time.time() - t0
    print(f"   ✓ Content-based model trained in {elapsed:.1f}s")
    print("   Saved: tfidf_vectorizer.pkl, top_n_similar.pkl, movies_df.pkl")


# ─── Collaborative Filtering Training ────────────────────────────────────────

def train_collaborative(db_session) -> None:
    """
    Build a sparse user × movie rating matrix and decompose it using
    sklearn TruncatedSVD to extract item latent factor vectors.

    This is mathematically equivalent to Surprise SVD but:
    - Pure Python / sklearn (no C compilation needed)
    - Fully compatible with Python 3.13+
    - Uses scipy sparse matrices for memory efficiency
    """
    print("\n🤝 Training Collaborative Filtering Model (TruncatedSVD)")
    t0 = time.time()

    rows = db_session.execute(
        text("""
            SELECT r.user_id, m.movielens_id, r.rating
            FROM ratings r
            JOIN movies m ON r.movie_id = m.id
        """)
    ).fetchall()

    if not rows:
        print("   ⚠  No ratings found. Skipping collaborative training.")
        print("      Run `python backend/seed_db.py` to populate ratings.")
        return

    ratings_df = pd.DataFrame(rows, columns=["user_id", "movie_id", "rating"])
    print(f"   Ratings : {len(ratings_df):,}")
    print(f"   Users   : {ratings_df['user_id'].nunique():,}")
    print(f"   Movies  : {ratings_df['movie_id'].nunique():,}")

    # Build index maps for users and movies
    user_ids = sorted(ratings_df["user_id"].unique())
    movie_ids = sorted(ratings_df["movie_id"].unique())
    user_idx_map = {uid: i for i, uid in enumerate(user_ids)}
    movie_idx_map = {mid: i for i, mid in enumerate(movie_ids)}

    row_indices = [user_idx_map[u] for u in ratings_df["user_id"]]
    col_indices = [movie_idx_map[m] for m in ratings_df["movie_id"]]
    data_values = ratings_df["rating"].values

    # Sparse user × movie matrix  shape: (n_users, n_movies)
    user_item_matrix = csr_matrix(
        (data_values, (row_indices, col_indices)),
        shape=(len(user_ids), len(movie_ids)),
        dtype=np.float32,
    )
    print(f"   Sparse matrix shape : {user_item_matrix.shape}")

    # TruncatedSVD — equivalent to PCA on a sparse matrix
    n_factors = min(100, len(movie_ids) - 1, len(user_ids) - 1)
    print(f"   Training TruncatedSVD with {n_factors} factors...")
    svd = TruncatedSVD(n_components=n_factors, random_state=42, n_iter=10)
    svd.fit(user_item_matrix)

    # Item latent factors: svd.components_ has shape (n_factors, n_movies)
    # Transpose → (n_movies, n_factors) so each row is one movie's factor vector
    item_factors = svd.components_.T  # shape: (n_movies, n_factors)

    collab_data = {
        "item_factors": item_factors,   # np.ndarray (n_movies, n_factors)
        "movie_ids": movie_ids,         # list[int] of MovieLens IDs (same order as item_factors)
    }
    joblib.dump(collab_data, os.path.join(MODELS_DIR, "svd_model.pkl"))

    elapsed = time.time() - t0
    print(f"   Item factors shape  : {item_factors.shape}")
    print(f"   ✓ Collaborative model trained in {elapsed:.1f}s")
    print("   Saved: svd_model.pkl")


# ─── Entry Point ─────────────────────────────────────────────────────────────

def main() -> None:
    print("\n🎬  Movie Recommendation System — Model Training")
    print("=" * 55)

    db = SessionLocal()
    try:
        movie_count = db.execute(text("SELECT COUNT(*) FROM movies")).scalar()
        rating_count = db.execute(text("SELECT COUNT(*) FROM ratings")).scalar()

        if movie_count == 0:
            print("\n❌ No movies in the database.")
            print("   Please run `python backend/seed_db.py` first.\n")
            sys.exit(1)

        print(f"\n✓ Found {movie_count:,} movies and {rating_count:,} ratings.")

        movies_df = build_content_features(db)
        train_content_based(movies_df)
        train_collaborative(db)

    finally:
        db.close()

    # Summary
    print(f"\n{'=' * 55}")
    print("✅  All models saved to /models directory!")
    print()
    for fname in sorted(os.listdir(MODELS_DIR)):
        if fname.endswith(".pkl"):
            size_kb = os.path.getsize(os.path.join(MODELS_DIR, fname)) / 1024
            print(f"   {fname:<32} {size_kb:>8.1f} KB")
    print(f"{'=' * 55}\n")


if __name__ == "__main__":
    main()
