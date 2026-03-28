import React from 'react';

interface LoadingSpinnerProps {
  lines?: number;
  className?: string;
}

const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({ lines = 4, className = '' }) => {
  const widths = ['w-full', 'w-5/6', 'w-4/6', 'w-3/4', 'w-2/3'];

  return (
    <div className={`space-y-3 ${className}`}>
      {Array.from({ length: lines }).map((_, i) => (
        <div
          key={i}
          className={`h-4 bg-gray-200 rounded animate-pulse ${widths[i % widths.length]}`}
        />
      ))}
    </div>
  );
};

export default LoadingSpinner;
