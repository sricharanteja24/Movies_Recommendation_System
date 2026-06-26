import { Clapperboard } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

/**
 * Top navigation bar shown on all pages.
 * Clicking the logo navigates back to the home page.
 */
export default function Navbar() {
  const navigate = useNavigate();

  return (
    <header className="fixed top-0 left-0 right-0 z-50 glass border-b border-dark-border">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center h-16">
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-2.5 group focus:outline-none"
          >
            <div className="w-9 h-9 rounded-xl bg-primary/10 border border-primary/30 flex items-center justify-center transition-all duration-200 group-hover:bg-primary/20 group-hover:border-primary/60">
              <Clapperboard className="w-5 h-5 text-primary" />
            </div>
            <span className="text-xl font-bold gradient-text">CineMatch</span>
          </button>

          <div className="ml-auto flex items-center gap-2">
            <span className="hidden sm:block text-xs text-gray-500 bg-dark-elevated border border-dark-border rounded-full px-3 py-1">
              Powered by ML
            </span>
          </div>
        </div>
      </div>
    </header>
  );
}
