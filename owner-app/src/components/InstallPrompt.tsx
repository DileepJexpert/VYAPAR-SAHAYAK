import { useState, useEffect } from 'react';
import { Download } from 'lucide-react';
import { useInstallPrompt } from '../hooks/useInstallPrompt';

const DISMISS_KEY = 'pwa_install_dismissed';
const DISMISS_DAYS = 7;

export default function InstallPrompt() {
  const { canInstall, promptInstall } = useInstallPrompt();
  const [dismissed, setDismissed] = useState(true);

  useEffect(() => {
    const raw = localStorage.getItem(DISMISS_KEY);
    if (raw) {
      const expiry = Number(raw);
      if (Date.now() < expiry) return;
      localStorage.removeItem(DISMISS_KEY);
    }
    setDismissed(false);
  }, []);

  if (!canInstall || dismissed) return null;

  function dismiss() {
    localStorage.setItem(DISMISS_KEY, String(Date.now() + DISMISS_DAYS * 86400000));
    setDismissed(true);
  }

  return (
    <div className="fixed bottom-16 inset-x-0 p-3 z-50 md:hidden">
      <div className="bg-white rounded-xl shadow-lg border p-4 flex items-center gap-3">
        <Download size={24} className="text-primary-600 flex-shrink-0" />
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium">Vyapar Sahayak install karein</p>
        </div>
        <button
          onClick={promptInstall}
          className="min-h-[44px] px-4 bg-primary-600 text-white rounded-lg text-sm font-medium"
        >
          Install
        </button>
        <button onClick={dismiss} className="min-h-[44px] px-2 text-sm text-gray-500">
          Baad mein
        </button>
      </div>
    </div>
  );
}
