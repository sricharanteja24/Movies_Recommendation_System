import { Star } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { getPosterUrl } from '../api/movieApi';

/**
 * MovieCard component — displayed in search results and recommendation grids.
 *
 * Props:
 *   movie  - Movie object from API { id, title, poster_path, release_year, genres, vote_average }
 *   index  - Card index used to stagger the fade-in animation
 */
export default function MovieCard({ movie, index = 0 }) {
  const navigate = useNavigate();
  const posterUrl = getPosterUrl(movie.poster_path);

  const handleClick = () => {
    navigate(`/movie/${movie.id}`);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <div
      className="movie-card group"
      style={{ animationDelay: `${index * 0.06}s` }}
      onClick={handleClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => e.key === 'Enter' && handleClick()}
      aria-label={`View details for ${movie.title}`}
    >
      {/* ── Poster ── */}
      <div className="relative aspect-[2/3] overflow-hidden bg-dark-elevated">
        {posterUrl ? (
          <img
            src={posterUrl}
            alt={`${movie.title} poster`}
            className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
            loading="lazy"
            onError={(e) => {
              e.currentTarget.style.display = 'none';
              e.currentTarget.nextElementSibling.style.display = 'flex';
            }}
          />
        ) : null}

        {/* Fallback poster placeholder */}
        <div
          className="absolute inset-0 flex flex-col items-center justify-center"
          style={{ display: posterUrl ? 'none' : 'flex' }}
        >
          <span className="text-5xl mb-3">🎬</span>
          <p className="text-xs text-gray-500 text-center px-3 line-clamp-2 leading-relaxed">
            {movie.title}
          </p>
        </div>

        {/* Card gradient overlay */}
        <div className="absolute inset-0 bg-card-gradient opacity-90 group-hover:opacity-70 transition-opacity duration-300" />

        {/* Rating badge */}
        <div className="absolute top-2.5 right-2.5 flex items-center gap-1 bg-black/70 backdrop-blur-sm rounded-full px-2 py-1 border border-white/10">
          <Star className="w-3 h-3 text-primary fill-primary" />
          <span className="text-xs font-semibold text-white tabular-nums">
            {(movie.vote_average || 0).toFixed(1)}
          </span>
        </div>

        {/* Year badge */}
        {movie.release_year && (
          <div className="absolute top-2.5 left-2.5 bg-black/70 backdrop-blur-sm rounded-full px-2 py-1 border border-white/10">
            <span className="text-xs text-gray-300 font-medium">{movie.release_year}</span>
          </div>
        )}
      </div>

      {/* ── Card Info ── */}
      <div className="p-3 space-y-2">
        <h3 className="text-sm font-semibold text-white line-clamp-1 group-hover:text-primary transition-colors duration-200">
          {movie.title}
        </h3>

        {/* Genres */}
        {movie.genres && movie.genres.length > 0 && (
          <div className="flex flex-wrap gap-1">
            {movie.genres.slice(0, 2).map((genre) => (
              <span key={genre} className="genre-badge">
                {genre}
              </span>
            ))}
            {movie.genres.length > 2 && (
              <span className="text-xs text-gray-500">+{movie.genres.length - 2}</span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
