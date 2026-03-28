import { formatAmount } from '../utils/formatters';

interface SummaryCardProps {
  title: string;
  value: number;
  subtitle?: string;
  emoji?: string;
}

export default function SummaryCard({ title, value, subtitle, emoji }: SummaryCardProps) {
  return (
    <div className="bg-white rounded-xl p-4 shadow-sm">
      <p className="text-sm text-gray-500">
        {emoji && <span className="mr-1">{emoji}</span>}
        {title}
      </p>
      <p className="text-2xl font-bold mt-1">{formatAmount(value)}</p>
      {subtitle && <p className="text-xs text-gray-400 mt-1">{subtitle}</p>}
    </div>
  );
}
