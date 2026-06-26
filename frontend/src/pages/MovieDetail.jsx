import { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  ArrowLeft,
  Star,
  Calendar,
  Tag,
  Info,
  AlertCircle,
} from 'lucide-react';
import Navbar from '../components/Navbar';
import RecommendationGrid from '../components/RecommendationGrid';
import { getMovie, getRecommendations, getPosterUrl } from '../api/movieApi';

/**
 * Movie Detail page — shown when a user clicks a movie card.
 *
 * Layout:
 *   1. Back button
 *   2. Hero section: large poster + movie metadata
 *   3. Overview paragraph
 *   4. "You May Also Like" recommendation grid
 */
export default function MovieDetail() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [movie, setMovie] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [movieLoading, setMovieLoading] = useState(true);
  const [recLoading, setRecLoading] = useState(true);
  const [movieError, setMovieError] = useState(null);
  const [recError, setRecError] = useState(null);

  // ── Fetch movie detail ──
  useEffect(() => {
    let cancelled = false;
    setMovieLoading(true);
    setMovieError(null);

    getMovie(id)
      .then((data) => {
        if (!cancelled) {
          setMovie(data);
          setMovieLoading(false);
        }
      })
      .catch((err) => {
        if (!cancelled) {
          setMovieError(
            err.response?.status === 404
              ? 'Movie not found.'
              : 'Failed to load movie details. Is the backend running?'
          );
          setMovieLoading(false);
        }
      });

    return () => { cancelled = true; };
  }, [id]);

  // ── Fetch recommendations ──
  const fetchRecommendations = useCallback(() => {
    setRecLoading(true);
    setRecError(null);

    getRecommendations(id)
      .then((data) => {
        setRecommendations(data.recommendations || []);
        setRecLoading(false);
      })
      .catch((err) => {
        const detail = err.response?.data?.detail || '';
        const isModelMissing = detail.includes('not found') || detail.includes('train.py');
        setRecError(
          isModelMissing
            ? 'ML models not found. Run `python ml/train.py` from the project root to enable recommendations.'
            : detail || 'Failed to load recommendations.'
        );
        setRecLoading(false);
      });
  }, [id]);

  useEffect(() => {
    fetchRecommendations();
  }, [fetchRecommendations]);

  const posterUrl = movie ? getPosterUrl(movie.poster_path) : null;

  return (
    <div className="min-h-screen bg-dark relative">
      <div className="stars-bg" aria-hidden="true" />
      <Navbar />

      <main className="relative z-10 pt-20 pb-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">

          {/* ── Back Button ── */}
          <button
            onClick={() => navigate(-1)}
            className="btn-ghost flex items-center gap-2 mb-8 text-sm"
            aria-label="Go back"
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>

          {/* ── Movie Loading ── */}
          {movieLoading && (
            <div className="flex gap-8">
              <div className="w-64 flex-shrink-0 aspect-[2/3] skeleton rounded-2xl" />
              <div className="flex-1 space-y-4 pt-4">
                <div className="skeleton h-8 rounded w-3/4" />
                <div className="skeleton h-5 rounded w-1/4" />
                <div className="flex gap-2">
                  {[1, 2, 3].map((i) => <div key={i} className="skeleton h-7 rounded-full w-20" />)}
                </div>
                <div className="space-y-2 mt-6">
                  {[1, 2, 3, 4].map((i) => <div key={i} className="skeleton h-4 rounded w-full" />)}
                </div>
              </div>
            </div>
          )}

          {/* ── Movie Error ── */}
          {!movieLoading && movieError && (
            <div className="flex flex-col items-center justify-center py-24 gap-4 text-center">
              <div className="w-16 h-16 rounded-full bg-red-900/20 border border-red-800/40 flex items-center justify-center">
                <AlertCircle className="w-8 h-8 text-red-400" />
              </div>
              <p className="text-gray-300 font-semibold text-lg">{movieError}</p>
              <button onClick={() => navigate('/')} className="btn-primary">
                Back to Search
              </button>
            </div>
          )}

          {/* ── Movie Detail ── */}
          {!movieLoading && movie && (
            <>
              {/* Hero: Poster + Metadata */}
              <article className="flex flex-col md:flex-row gap-8 lg:gap-12 animate-slide-up">

                {/* Poster */}
                <div className="w-full md:w-64 lg:w-72 flex-shrink-0">
                  <div className="relative rounded-2xl overflow-hidden border border-dark-border shadow-2xl aspect-[2/3] bg-dark-elevated animate-pulse-glow">
                    {posterUrl ? (
                      <img
                        src={posterUrl}
                        alt={`${movie.title} poster`}
                        className="w-full h-full object-cover"
                        onError={(e) => {
                          e.currentTarget.style.display = 'none';
                          e.currentTarget.nextElementSibling.style.display = 'flex';
                        }}
                      />
                    ) : null}
                    {/* Poster fallback */}
                    <div
                      className="absolute inset-0 flex flex-col items-center justify-center gap-3"
                      style={{ display: posterUrl ? 'none' : 'flex' }}
                    >
                      <span className="text-7xl">🎬</span>
                      <p className="text-gray-500 text-sm text-center px-4">{movie.title}</p>
                    </div>
                  </div>
                </div>

                {/* Metadata */}
                <div className="flex-1 min-w-0">
                  {/* Title */}
                  <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black text-white leading-tight mb-3">
                    {movie.title}
                  </h1>

                  {/* Stats row */}
                  <div className="flex flex-wrap items-center gap-4 mb-5">
                    {/* Rating */}
                    <div className="star-rating">
                      <Star className="w-5 h-5 fill-primary" />
                      <span className="text-xl font-bold text-white">{movie.vote_average?.toFixed(1)}</span>
                      <span className="text-gray-500 text-sm">/ 10</span>
                    </div>

                    {/* Divider */}
                    <div className="w-px h-5 bg-dark-border" />

                    {/* Year */}
                    {movie.release_year && (
                      <div className="flex items-center gap-1.5 text-gray-400">
                        <Calendar className="w-4 h-4" />
                        <span className="font-medium">{movie.release_year}</span>
                      </div>
                    )}
                  </div>

                  {/* Genres */}
                  {movie.genres && movie.genres.length > 0 && (
                    <div className="mb-6">
                      <div className="flex items-center gap-2 text-xs text-gray-500 uppercase tracking-wider mb-2">
                        <Tag className="w-3.5 h-3.5" />
                        <span>Genres</span>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {movie.genres.map((genre) => (
                          <span key={genre} className="genre-badge text-sm px-3 py-1">
                            {genre}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Divider */}
                  <div className="border-t border-dark-border mb-6" />

                  {/* Overview */}
                  <div>
                    <div className="flex items-center gap-2 text-xs text-gray-500 uppercase tracking-wider mb-3">
                      <Info className="w-3.5 h-3.5" />
                      <span>Overview</span>
                    </div>
                    {movie.overview ? (
                      <p className="text-gray-300 leading-relaxed text-base">
                        {movie.overview}
                      </p>
                    ) : (
                      <p className="text-gray-600 italic text-sm">
                        No overview available for this movie.{' '}
                        <span className="not-italic text-gray-500">
                          Add your TMDB API key and re-run the seed script to fetch overviews.
                        </span>
                      </p>
                    )}
                  </div>
                </div>
              </article>

              {/* ── Divider ── */}
              <div className="border-t border-dark-border mt-12" />

              {/* ── Recommendations ── */}
              <RecommendationGrid
                recommendations={recommendations}
                isLoading={recLoading}
                error={recError}
                onRetry={fetchRecommendations}
              />
            </>
          )}
        </div>
      </main>
    </div>
  );
}
