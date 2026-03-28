import { formatAmount } from '../utils/formatters';

type TxnType = 'SALE' | 'PURCHASE' | 'PAYMENT_IN' | 'PAYMENT_OUT' | 'EXPENSE';

interface TransactionCardProps {
  id: string;
  type: TxnType;
  amount: number;
  contactName?: string;
  paymentMode: string;
  productName?: string;
  quantity?: number;
  createdAt: string;
  onClick?: () => void;
}

const TYPE_CONFIG: Record<TxnType, { emoji: string; label: string; color: string }> = {
  SALE:        { emoji: '🛒', label: 'Sale',        color: 'text-green-600' },
  PURCHASE:    { emoji: '📦', label: 'Purchase',    color: 'text-orange-600' },
  PAYMENT_IN:  { emoji: '💰', label: 'Payment In',  color: 'text-blue-600' },
  PAYMENT_OUT: { emoji: '💸', label: 'Payment Out', color: 'text-red-600' },
  EXPENSE:     { emoji: '🧾', label: 'Expense',     color: 'text-gray-600' },
};

export default function TransactionCard(props: TransactionCardProps) {
  const cfg = TYPE_CONFIG[props.type];
  const time = new Date(props.createdAt).toLocaleTimeString('en-IN', {
    hour: '2-digit', minute: '2-digit',
  });

  return (
    <button
      onClick={props.onClick}
      className="w-full flex items-center gap-3 bg-white p-3 rounded-lg shadow-sm min-h-[44px] text-left active:bg-gray-50"
    >
      <span className="text-2xl">{cfg.emoji}</span>
      <div className="flex-1 min-w-0">
        <div className="flex justify-between items-baseline">
          <span className={`font-medium text-sm ${cfg.color}`}>{cfg.label}</span>
          <span className={`font-semibold ${cfg.color}`}>{formatAmount(props.amount)}</span>
        </div>
        <div className="flex justify-between text-xs text-gray-500 mt-0.5">
          <span className="truncate">{props.contactName || props.productName || ''}</span>
          <span className="flex-shrink-0 ml-2">{time}</span>
        </div>
        <span className="inline-block mt-1 text-[10px] px-1.5 py-0.5 bg-gray-100 rounded text-gray-600">
          {props.paymentMode}
        </span>
      </div>
    </button>
  );
}
