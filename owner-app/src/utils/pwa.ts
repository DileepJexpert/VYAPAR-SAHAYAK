import { useEffect, useRef, useState, useCallback } from 'react';

interface BeforeInstallPromptEvent extends Event {
  prompt(): Promise<void>;
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

interface UseInstallPromptReturn {
  /** Whether the install prompt is available */
  canInstall: boolean;
  /** Trigger the native install prompt */
  promptInstall: () => Promise<void>;
  /** Whether the user dismissed the prompt */
  isDismissed: boolean;
}

/**
 * Hook to manage PWA install prompt.
 * Listens for `beforeinstallprompt` and exposes install controls.
 */
export function useInstallPrompt(): UseInstallPromptReturn {
  const deferredPrompt = useRef<BeforeInstallPromptEvent | null>(null);
  const [canInstall, setCanInstall] = useState(false);
  const [isDismissed, setIsDismissed] = useState(false);

  useEffect(() => {
    const handler = (e: Event) => {
      e.preventDefault();
      deferredPrompt.current = e as BeforeInstallPromptEvent;
      setCanInstall(true);
      setIsDismissed(false);
    };

    window.addEventListener('beforeinstallprompt', handler);

    // Detect if already installed
    const onInstalled = () => {
      setCanInstall(false);
      deferredPrompt.current = null;
    };
    window.addEventListener('appinstalled', onInstalled);

    return () => {
      window.removeEventListener('beforeinstallprompt', handler);
      window.removeEventListener('appinstalled', onInstalled);
    };
  }, []);

  const promptInstall = useCallback(async () => {
    if (!deferredPrompt.current) return;

    await deferredPrompt.current.prompt();
    const { outcome } = await deferredPrompt.current.userChoice;

    if (outcome === 'dismissed') {
      setIsDismissed(true);
    }

    deferredPrompt.current = null;
    setCanInstall(false);
  }, []);

  return { canInstall, promptInstall, isDismissed };
}
