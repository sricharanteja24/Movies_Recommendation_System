"""
Hybrid Recommendation Engine.

Combines Content-Based Filtering and Collaborative Filtering using
rank-based score fusion with configurable weights.

Strategy:
    - Gather a pool of candidates from both engines (3× the requested count).
    - Assign rank-based scores: rank 0 gets pool_size points, rank 1 gets
      pool_size-1 points, etc.
    - Multiply content-based scores by CONTENT_WEIGHT (0.6).
    - Multiply collaborative scores by COLLAB_WEIGHT (0.4).
    - Sum scores for movies appearing in both lists (bonus for consensus).
    - Return the top-N unique movies by combined score.

Fallback behaviour:
    - If the movie has no collaborative data (not in the training set),
      falls back to pure content-based recommendations.
    - If the movie has no content data either, returns an empty list.
"""

import os
import sys

# Ensure the ml/ directory is always in sys.path so that sibling modules
# (content_based, collaborative) can be imported whether hybrid.py is:
#   - run directly (python ml/hybrid.py)
#   - imported as ml.hybrid from the backend router
_ml_dir = os.path.dirname(os.path.abspath(__file__))
if _ml_dir not in sys.path:
    sys.path.insert(0, _ml_dir)

from typing import List

from content_based import get_content_recommendations
from collaborative import get_collaborative_recommendations

CONTENT_WEIGHT: float = 0.6
COLLAB_WEIGHT: float = 0.4


def get_hybrid_recommendations(movielens_id: int, n: int = 10) -> List[int]:
    """
    Return the top-N hybrid recommendations for a movie.

    Args:
        movielens_id: The MovieLens movie ID to generate recommendations for.
        n: Number of recommendations to return.

    Returns:
        List of MovieLens IDs ordered by hybrid score (highest first).
    """
    pool_size = n * 3  # Larger pool for better score fusion

    content_ids = get_content_recommendations(movielens_id, n=pool_size)
    collab_ids = get_collaborative_recommendations(movielens_id, n=pool_size)

    # Pure content-based fallback when collaborative has no data
    if not collab_ids:
        return content_ids[:n]

    # Rank-based score: highest-ranked item scores pool_size points
    content_scores: dict[int, float] = {
        mid: (pool_size - rank) * CONTENT_WEIGHT
        for rank, mid in enumerate(content_ids)
    }
    collab_scores: dict[int, float] = {
        mid: (pool_size - rank) * COLLAB_WEIGHT
        for rank, mid in enumerate(collab_ids)
    }

    # Merge into a combined score dict
    all_ids = set(content_ids) | set(collab_ids)
    combined: dict[int, float] = {
        mid: content_scores.get(mid, 0.0) + collab_scores.get(mid, 0.0)
        for mid in all_ids
    }

    # Sort by score descending and return top-N
    ranked = sorted(combined, key=lambda x: combined[x], reverse=True)
    return ranked[:n]
