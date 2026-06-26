/**
 * Loading skeleton placeholders that match the MovieCard layout.
 *
 * Props:
 *   count  - Number of skeleton cards to render (default: 6)
 */
export default function LoadingSkeleton({ count = 6 }) {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-6 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="bg-dark-card rounded-xl overflow-hidden border border-dark-border">
          {/* Poster skeleton */}
          <div className="aspect-[2/3] skeleton" />
          {/* Info skeleton */}
          <div className="p-3 space-y-2">
            <div className="skeleton h-3 rounded w-4/5" />
            <div className="skeleton h-3 rounded w-3/5" />
            <div className="flex gap-1">
              <div className="skeleton h-5 rounded-full w-14" />
              <div className="skeleton h-5 rounded-full w-12" />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

/**
 * Horizontal scroll skeleton for the "You May Also Like" section.
 */
export function HorizontalSkeleton({ count = 5 }) {
  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="bg-dark-card rounded-xl overflow-hidden border border-dark-border">
          <div className="aspect-[2/3] skeleton" />
          <div className="p-3 space-y-2">
            <div className="skeleton h-3 rounded w-4/5" />
            <div className="skeleton h-3 rounded w-3/5" />
          </div>
        </div>
      ))}
    </div>
  );
}
