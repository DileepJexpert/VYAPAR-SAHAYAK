import { formatAmount } from '../utils/formatters';

interface BalanceBadgeProps {
  amount: number;
  size?: 'sm' | 'md' | 'lg';
}

const SIZE_CLS = {
  sm: 'text-xs px-2 py-0.5',
  md: 'text-sm px-3 py-1',
  lg: 'text-base px-4 py-1.5',
} as const;

export default function BalanceBadge({ amount, size = 'md' }: BalanceBadgeProps) {
  const s = SIZE_CLS[size];

  if (amount > 0) {
    return (
      <span className={`inline-block rounded-full font-medium bg-red-100 text-red-700 ${s}`}>
        {formatAmount(amount)} udhar
      </span>
    );
  }
  if (amount < 0) {
    return (
      <span className={`inline-block rounded-full font-medium bg-blue-100 text-blue-700 ${s}`}>
        {formatAmount(Math.abs(amount))} dena hai
      </span>
    );
  }
  return (
    <span className={`inline-block rounded-full font-medium bg-green-100 text-green-700 ${s}`}>
      Clear ✅
    </span>
  );
}
