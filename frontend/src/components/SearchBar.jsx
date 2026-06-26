import { useState, useRef } from 'react';
import { Search, X } from 'lucide-react';

/**
 * SearchBar component with clear button and keyboard submission.
 *
 * Props:
 *   onSearch(query)  - Called when the user submits a search
 *   isLoading        - Disables the button while a search is in progress
 */
export default function SearchBar({ onSearch, isLoading = false }) {
  const [query, setQuery] = useState('');
  const inputRef = useRef(null);

  const handleSubmit = (e) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (trimmed) {
      onSearch(trimmed);
    }
  };

  const handleClear = () => {
    setQuery('');
    inputRef.current?.focus();
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="w-full max-w-2xl mx-auto"
      role="search"
      aria-label="Movie search"
    >
      <div className="flex gap-3">
        {/* Input wrapper */}
        <div className="relative flex-1">
          <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-500 pointer-events-none" />
          <input
            ref={inputRef}
            id="movie-search-input"
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search movies… e.g. Batman, Interstellar"
            className="search-input pl-12 pr-12"
            autoComplete="off"
            spellCheck="false"
            disabled={isLoading}
          />
          {/* Clear button */}
          {query && (
            <button
              type="button"
              onClick={handleClear}
              className="absolute right-3 top-1/2 -translate-y-1/2 w-6 h-6 rounded-full bg-dark-muted flex items-center justify-center text-gray-400 hover:text-white hover:bg-gray-600 transition-colors"
              aria-label="Clear search"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        {/* Search button */}
        <button
          type="submit"
          id="movie-search-button"
          disabled={isLoading || !query.trim()}
          className="btn-primary flex items-center gap-2 min-w-[120px] justify-center disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isLoading ? (
            <>
              <span className="w-4 h-4 border-2 border-dark/40 border-t-dark rounded-full animate-spin" />
              <span>Searching</span>
            </>
          ) : (
            <>
              <Search className="w-4 h-4" />
              <span>Search</span>
            </>
          )}
        </button>
      </div>
    </form>
  );
}
