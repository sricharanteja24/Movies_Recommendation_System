import axios from 'axios';

/**
 * Axios instance configured to talk to the FastAPI backend.
 *
 * During development the Vite proxy (vite.config.js) forwards requests to
 * http://localhost:8000, so the base URL is just '/' here.
 */
const api = axios.create({
  baseURL: 'http://localhost:8000',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ─── TMDB Image Helper ────────────────────────────────────────────────────────

const TMDB_IMAGE_BASE = 'https://image.tmdb.org/t/p/w500';

/**
 * Convert a TMDB poster path to a full image URL.
 * Returns null when no poster path is available.
 *
 * @param {string|null} posterPath - e.g. '/abc123.jpg'
 * @returns {string|null}
 */
export function getPosterUrl(posterPath) {
  if (!posterPath) return null;
  return `${TMDB_IMAGE_BASE}${posterPath}`;
}

// ─── API Functions ────────────────────────────────────────────────────────────

/**
 * Search for movies by title (partial, case-insensitive).
 *
 * @param {string} query - Search string.
 * @param {number} [limit=20] - Maximum results to return.
 * @returns {Promise<{results: Movie[], total: number}>}
 */
export async function searchMovies(query, limit = 20) {
  const response = await api.get('/search', {
    params: { query, limit },
  });
  return response.data;
}

/**
 * Get full movie details for the Movie Detail page.
 *
 * @param {number} movieId - Database primary key.
 * @returns {Promise<MovieDetail>}
 */
export async function getMovie(movieId) {
  const response = await api.get(`/movie/${movieId}`);
  return response.data;
}

/**
 * Get hybrid recommendations for a movie.
 *
 * @param {number} movieId - Database primary key.
 * @param {number} [n=10] - Number of recommendations.
 * @returns {Promise<{movie_id: number, recommendations: Movie[]}>}
 */
export async function getRecommendations(movieId, n = 10) {
  const response = await api.get(`/recommend/${movieId}`, {
    params: { n },
  });
  return response.data;
}

export default api;
