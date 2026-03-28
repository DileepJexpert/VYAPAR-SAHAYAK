import { useState, useRef, useCallback, type ReactNode, type TouchEvent } from 'react';

interface PullToRefreshProps {
  onRefresh: () => Promise<void>;
  children: ReactNode;
}

const THRESHOLD = 80;

export default function PullToRefresh({ onRefresh, children }: PullToRefreshProps) {
  const [pulling, setPulling] = useState(0);
  const [refreshing, setRefreshing] = useState(false);
  const startY = useRef(0);
  const containerRef = useRef<HTMLDivElement>(null);

  const onTouchStart = useCallback((e: TouchEvent) => {
    if (containerRef.current && containerRef.current.scrollTop === 0) {
      startY.current = e.touches[0].clientY;
    } else {
      startY.current = 0;
    }
  }, []);

  const onTouchMove = useCallback((e: TouchEvent) => {
    if (!startY.current || refreshing) return;
    const diff = Math.max(0, e.touches[0].clientY - startY.current);
    setPulling(Math.min(diff, THRESHOLD + 20));
  }, [refreshing]);

  const onTouchEnd = useCallback(async () => {
    if (pulling >= THRESHOLD && !refreshing) {
      setRefreshing(true);
      setPulling(THRESHOLD);
      try { await onRefresh(); } finally {
        setRefreshing(false);
        setPulling(0);
      }
    } else {
      setPulling(0);
    }
    startY.current = 0;
  }, [pulling, refreshing, onRefresh]);

  return (
    <div ref={containerRef} className="overflow-auto h-full"
      onTouchStart={onTouchStart} onTouchMove={onTouchMove} onTouchEnd={onTouchEnd}
    >
      {pulling > 0 && (
        <div className="flex justify-center py-2" style={{ height: pulling }}>
          <div className={`w-6 h-6 border-2 border-primary-600 border-t-transparent rounded-full ${
            refreshing ? 'animate-spin' : ''
          }`} style={{ opacity: Math.min(pulling / THRESHOLD, 1) }} />
        </div>
      )}
      {children}
    </div>
  );
}
