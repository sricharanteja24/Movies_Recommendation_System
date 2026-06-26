import { useState, useCallback } from 'react';
import { Film, TrendingUp, Zap } from 'lucide-react';
import Navbar from '../components/Navbar';
import SearchBar from '../components/SearchBar';
import MovieCard from '../components/MovieCard';
import LoadingSkeleton from '../components/LoadingSkeleton';
import { searchMovies } from '../api/movieApi';

/**
 * Home page — the main entry point of the application.
 *
 * Layout:
 *   1. Hero section with title and search bar
 *   2. Feature badges (Content-Based, Collaborative, Hybrid)
 *   3. Search results grid (appears after a successful search)
 */
export default function Home() {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [hasSearched, setHasSearched] = useState(false);

  const handleSearch = useCallback(async (searchQuery) => {
    setQuery(searchQuery);
    setIsLoading(true);
    setError(null);
    setHasSearched(true);

    try {
      const data = await searchMovies(searchQuery);
      setResults(data.results || []);
    } catch (err) {
      const msg =
        err.response?.data?.detail ||
        (err.code === 'ECONNREFUSED'
          ? 'Cannot connect to backend. Make sure uvicorn is running on port 8000.'
          : 'Something went wrong. Please try again.');
      setError(msg);
      setResults([]);
    } finally {
      setIsLoading(false);
    }
  }, []);

  return (
    <div className="min-h-screen bg-dark relative">
      {/* Background star effect */}
      <div className="stars-bg" aria-hidden="true" />

      <Navbar />

      <main className="relative z-10 pt-16">
        {/* ── Hero Section ── */}
        <section className="relative flex flex-col items-center justify-center px-4 py-20 sm:py-28 text-center">
          <div className="hero-glow" aria-hidden="true" />

          {/* Badge */}
          <div className="inline-flex items-center gap-2 bg-primary/10 border border-primary/30 rounded-full px-4 py-1.5 mb-6 animate-fade-in">
            <Zap className="w-3.5 h-3.5 text-primary" />
            <span className="text-xs font-semibold text-primary tracking-wide uppercase">
              AI-Powered Recommendations
            </span>
          </div>

          {/* Title */}
          <h1 className="text-5xl sm:text-6xl lg:text-7xl font-black tracking-tight mb-4 animate-fade-in" style={{ animationDelay: '0.1s' }}>
            <span className="gradient-text">Cine</span>
            <span className="text-white">Match</span>
          </h1>

          <p className="text-gray-400 text-lg sm:text-xl max-w-xl mb-10 leading-relaxed animate-fade-in" style={{ animationDelay: '0.2s' }}>
            Search any movie, explore details, and discover your next favourite film with hybrid ML recommendations.
          </p>

          {/* Search Bar */}
          <div className="w-full animate-fade-in" style={{ animationDelay: '0.3s' }}>
            <SearchBar onSearch={handleSearch} isLoading={isLoading} />
          </div>

          {/* Feature badges */}
          <div className="flex flex-wrap justify-center gap-3 mt-8 animate-fade-in" style={{ animationDelay: '0.4s' }}>
            {[
              { icon: Film, label: 'Content-Based', desc: 'TF-IDF + Cosine Similarity' },
              { icon: TrendingUp, label: 'Collaborative', desc: 'Surprise SVD' },
              { icon: Zap, label: 'Hybrid Engine', desc: '60% + 40% fusion' },
            ].map(({ icon: Icon, label, desc }) => (
              <div
                key={label}
                className="flex items-center gap-2 bg-dark-elevated border border-dark-border rounded-xl px-4 py-2"
              >
                <Icon className="w-4 h-4 text-primary flex-shrink-0" />
                <div className="text-left">
                  <p className="text-xs font-semibold text-white leading-tight">{label}</p>
                  <p className="text-xs text-gray-500">{desc}</p>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* ── Results Section ── */}
        {hasSearched && (
          <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-16">
            {/* Results header */}
            {!isLoading && !error && (
              <div className="flex items-center justify-between mb-6">
                <h2 className="section-title">
                  {results.length > 0
                    ? `Results for "${query}"`
                    : `No results for "${query}"`}
                </h2>
                {results.length > 0 && (
                  <span className="text-sm text-gray-500">
                    {results.length} movie{results.length !== 1 ? 's' : ''} found
                  </span>
                )}
              </div>
            )}

            {/* Loading skeleton */}
            {isLoading && <LoadingSkeleton count={12} />}

            {/* Error state */}
            {!isLoading && error && (
              <div className="flex flex-col items-center justify-center py-20 gap-4 text-center">
                <div className="w-16 h-16 rounded-full bg-red-900/20 border border-red-800/40 flex items-center justify-center text-3xl">
                  ⚠️
                </div>
                <div>
                  <p className="text-gray-300 font-semibold text-lg">Search failed</p>
                  <p className="text-gray-500 mt-1 max-w-md text-sm">{error}</p>
                </div>
              </div>
            )}

            {/* Empty state */}
            {!isLoading && !error && results.length === 0 && (
              <div className="flex flex-col items-center justify-center py-20 gap-4 text-center">
                <div className="text-6xl mb-2">🔍</div>
                <p className="text-gray-300 font-semibold text-lg">No movies found</p>
                <p className="text-gray-500 max-w-sm text-sm">
                  Try a different search term. For example: "batman", "interstellar", or "dark".
                </p>
              </div>
            )}

            {/* Results grid */}
            {!isLoading && !error && results.length > 0 && (
              <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
                {results.map((movie, i) => (
                  <MovieCard key={movie.id} movie={movie} index={i} />
                ))}
              </div>
            )}
          </section>
        )}

        {/* ── Initial hint when no search yet ── */}
        {!hasSearched && (
          <div className="text-center pb-16 text-gray-600 text-sm animate-fade-in" style={{ animationDelay: '0.5s' }}>
            Try searching for <span className="text-gray-400">"batman"</span>,{' '}
            <span className="text-gray-400">"interstellar"</span>, or{' '}
            <span className="text-gray-400">"dark knight"</span>
          </div>
        )}
      </main>
    </div>
  );
}
