import { AlertTriangle } from 'lucide-react';
import { formatAmount } from '../utils/formatters';

interface ProductCardProps {
  name: string;
  sellingPrice: number;
  unit: string;
  currentStock: number;
  lowStockThreshold?: number;
  onClick?: () => void;
}

export default function ProductCard({ name, sellingPrice, unit, currentStock, lowStockThreshold, onClick }: ProductCardProps) {
  const isLow = lowStockThreshold != null && currentStock <= lowStockThreshold;

  return (
    <button
      onClick={onClick}
      className="w-full flex items-center gap-3 bg-white p-3 rounded-lg shadow-sm min-h-[44px] text-left active:bg-gray-50"
    >
      <div className="flex-1 min-w-0">
        <p className="font-medium text-sm truncate">{name}</p>
        <p className="text-xs text-gray-500 mt-0.5">
          {formatAmount(sellingPrice)} / {unit}
        </p>
        <div className="flex items-center gap-1 mt-1">
          <span className={`text-xs font-medium ${isLow ? 'text-red-600' : 'text-gray-600'}`}>
            Stock: {currentStock} {unit}
          </span>
          {isLow && <AlertTriangle size={14} className="text-red-500" />}
        </div>
      </div>
    </button>
  );
}
