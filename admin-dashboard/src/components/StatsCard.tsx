import React from 'react';
import { LucideIcon } from 'lucide-react';

interface StatsCardProps {
  title: string;
  value: string | number;
  change?: string;
  changeType?: 'positive' | 'negative' | 'neutral';
  icon?: LucideIcon;
}

const changeColors: Record<string, string> = {
  positive: 'text-green-600',
  negative: 'text-red-600',
  neutral: 'text-gray-500',
};

const StatsCard: React.FC<StatsCardProps> = ({ title, value, change, changeType = 'neutral', icon: Icon }) => {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 relative">
      {Icon && (
        <div className="absolute top-4 right-4 w-10 h-10 rounded-lg bg-primary-50 flex items-center justify-center">
          <Icon className="w-5 h-5 text-primary-600" />
        </div>
      )}
      <p className="text-sm font-medium text-gray-500">{title}</p>
      <p className="mt-2 text-3xl font-semibold text-gray-900">{value}</p>
      {change && (
        <p className={`mt-1 text-sm ${changeColors[changeType]}`}>{change}</p>
      )}
    </div>
  );
};

export default StatsCard;
