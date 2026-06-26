import { AlertCircle, RefreshCw, Cpu } from 'lucide-react';
import MovieCard from './MovieCard';
import { HorizontalSkeleton } from './LoadingSkeleton';

/**
 * RecommendationGrid — the "You May Also Like" section on the Movie Detail page.
 *
 * Props:
 *   recommendations  - Array of recommended movie objects
 *   isLoading        - Show skeleton when true
 *   error            - Error message string, or null
 *   onRetry()        - Called when the user clicks the retry button
 */
export default function RecommendationGrid({ recommendations, isLoading, error, onRetry }) {
  return (
    <section className="mt-12" aria-labelledby="recommendations-heading">
      {/* ── Section Header ── */}
      <div className="flex items-center justify-between mb-6">
        <h2 id="recommendations-heading" className="section-title">
          You May Also Like
        </h2>
        <div className="flex items-center gap-1.5 text-xs text-gray-500 bg-dark-elevated border border-dark-border rounded-full px-3 py-1">
          <Cpu className="w-3.5 h-3.5 text-primary" />
          <span>Hybrid ML</span>
        </div>
      </div>

      {/* ── Loading State ── */}
      {isLoading && <HorizontalSkeleton count={5} />}

      {/* ── Error State ── */}
      {!isLoading && error && (
        <div className="flex flex-col items-center justify-center py-16 gap-4 text-center">
          <div className="w-14 h-14 rounded-full bg-red-900/20 border border-red-800/40 flex items-center justify-center">
            <AlertCircle className="w-7 h-7 text-red-400" />
          </div>
          <div>
            <p className="text-gray-300 font-medium">Recommendations unavailable</p>
            <p className="text-sm text-gray-500 mt-1 max-w-md">{error}</p>
          </div>
          {onRetry && (
            <button
              onClick={onRetry}
              className="btn-ghost flex items-center gap-2 text-sm"
            >
              <RefreshCw className="w-4 h-4" />
              Try Again
            </button>
          )}
        </div>
      )}

      {/* ── Results Grid ── */}
      {!isLoading && !error && recommendations.length > 0 && (
        <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
          {recommendations.map((movie, i) => (
            <MovieCard key={movie.id} movie={movie} index={i} />
          ))}
        </div>
      )}

      {/* ── Empty State ── */}
      {!isLoading && !error && recommendations.length === 0 && (
        <div className="text-center py-12">
          <p className="text-gray-500">No recommendations found for this movie.</p>
          <p className="text-xs text-gray-600 mt-1">
            Try running <code className="bg-dark-elevated px-1.5 py-0.5 rounded text-primary">python ml/train.py</code> first.
          </p>
        </div>
      )}
    </section>
  );
}
