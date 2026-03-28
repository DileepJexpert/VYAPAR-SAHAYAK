import { useNavigate } from 'react-router-dom';
import { ChevronLeft } from 'lucide-react';

interface TopBarProps {
  title: string;
  showBack?: boolean;
}

export default function TopBar({ title, showBack }: TopBarProps) {
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 h-14 bg-white shadow-sm z-40 flex items-center px-4 gap-3">
      {showBack && (
        <button
          onClick={() => navigate(-1)}
          className="min-w-[44px] min-h-[44px] flex items-center justify-center -ml-2"
          aria-label="Go back"
        >
          <ChevronLeft size={24} />
        </button>
      )}
      <h1 className="text-lg font-semibold truncate">{title}</h1>
    </header>
  );
}
