import { Phone } from 'lucide-react';
import { formatAmount } from '../utils/formatters';

interface ContactCardProps {
  id: string;
  name: string;
  contactType: string;
  runningBalance: number;
  phoneNumber?: string;
  onClick?: () => void;
}

function balanceInfo(paisa: number) {
  if (paisa > 0) return { text: `${formatAmount(paisa)} udhar`, cls: 'text-red-600' };
  if (paisa < 0) return { text: `${formatAmount(Math.abs(paisa))} dena hai`, cls: 'text-blue-600' };
  return { text: 'Clear', cls: 'text-green-600' };
}

export default function ContactCard({ name, contactType, runningBalance, phoneNumber, onClick }: ContactCardProps) {
  const bal = balanceInfo(runningBalance);

  return (
    <button
      onClick={onClick}
      className="w-full flex items-center gap-3 bg-white p-3 rounded-lg shadow-sm min-h-[44px] text-left active:bg-gray-50"
    >
      <div className="w-10 h-10 rounded-full bg-gray-100 flex items-center justify-center text-lg font-semibold text-gray-600">
        {name.charAt(0).toUpperCase()}
      </div>
      <div className="flex-1 min-w-0">
        <div className="flex justify-between items-baseline">
          <span className="font-medium text-sm truncate">{name}</span>
          <span className={`text-sm font-semibold ${bal.cls}`}>{bal.text}</span>
        </div>
        <span className="text-[10px] px-1.5 py-0.5 bg-gray-100 rounded text-gray-500 mt-0.5 inline-block">
          {contactType}
        </span>
      </div>
      {phoneNumber && (
        <div className="min-w-[44px] min-h-[44px] flex items-center justify-center text-gray-400">
          <Phone size={18} />
        </div>
      )}
    </button>
  );
}
