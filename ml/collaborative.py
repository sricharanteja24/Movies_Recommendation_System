"""
Collaborative Filtering Recommendation Engine.

Uses scikit-learn TruncatedSVD (matrix factorization) on the MovieLens
user-item rating matrix to learn item latent factor vectors.

Item-to-item recommendations are computed via cosine similarity in the
latent factor space — identical concept to Surprise SVD, but uses
sklearn which supports Python 3.13+ and requires no compilation.

Algorithm:
    1. Build a sparse user × movie rating matrix.
    2. Apply TruncatedSVD to decompose into latent factors.
    3. Extract item factor vectors (columns of Vᵀ, i.e. svd.components_.T).
    4. At inference: cosine similarity between the target movie's factor
       vector and all other movies → top-N most similar.

Models required (produced by ml/train.py):
    models/svd_model.pkl  — dict with keys:
                            'item_factors': np.ndarray (n_movies, n_factors)
                            'movie_ids':    list[int]  (MovieLens IDs)
"""

import os
import joblib
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List

MODELS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models")

# Module-level cache
_collab_data = None
_item_ids: List[int] | None = None
_item_factors: np.ndarray | None = None


def _load_models() -> None:
    """Load item factor data from disk (cached after first call)."""
    global _collab_data, _item_ids, _item_factors

    if _collab_data is not None:
        return

    path = os.path.join(MODELS_DIR, "svd_model.pkl")
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"SVD model not found at: {path}\n"
            "Run `python ml/train.py` from the project root."
        )

    _collab_data = joblib.load(path)
    _item_ids = _collab_data["movie_ids"]          # list of MovieLens IDs
    _item_factors = _collab_data["item_factors"]   # shape: (n_movies, n_factors)


def get_collaborative_recommendations(movielens_id: int, n: int = 10) -> List[int]:
    """
    Return the top-N collaborative filtering recommendations for a movie.

    Computes cosine similarity between the target movie's SVD item factor
    vector and all other movies in the training set.

    Args:
        movielens_id: The MovieLens movie ID.
        n: Number of recommendations to return.

    Returns:
        List of MovieLens IDs ordered by latent factor similarity (highest first).
        Returns an empty list if the movie was not in the training set.
    """
    _load_models()

    if movielens_id not in _item_ids:  # type: ignore[operator]
        return []

    target_idx = _item_ids.index(movielens_id)  # type: ignore[union-attr]
    target_vec = _item_factors[target_idx].reshape(1, -1)  # type: ignore[index]

    # Cosine similarity of target vs all movies → shape: (n_movies,)
    sims = cosine_similarity(target_vec, _item_factors)[0]  # type: ignore[arg-type]

    # Argsort descending, exclude the target movie itself
    ranked = np.argsort(sims)[::-1]
    ranked = [i for i in ranked if i != target_idx][:n]

    return [_item_ids[i] for i in ranked]  # type: ignore[index]
