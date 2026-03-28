import { useParams, useNavigate } from 'react-router-dom';
import { Phone, MessageCircle, Bell, Pencil } from 'lucide-react';
import { useContactDetail, useTransactions } from '../hooks/useApi';
import TopBar from '../components/TopBar';
import BalanceBadge from '../components/BalanceBadge';
import TransactionCard from '../components/TransactionCard';
import EmptyState from '../components/EmptyState';

export default function ContactDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: contact, isLoading } = useContactDetail(id);
  const { data: txns } = useTransactions({ contactId: id, limit: 20 });

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <TopBar title="Contact" showBack />
        <div className="flex items-center justify-center h-64 text-gray-400">Loading...</div>
      </div>
    );
  }

  if (!contact) {
    return (
      <div className="min-h-screen bg-gray-50">
        <TopBar title="Contact" showBack />
        <EmptyState title="Not found" description="Contact nahi mila" />
      </div>
    );
  }

  const typeBadge = contact.type === 'customer'
    ? 'bg-blue-100 text-blue-700'
    : contact.type === 'supplier'
      ? 'bg-orange-100 text-orange-700'
      : 'bg-purple-100 text-purple-700';

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title={contact.name} showBack />
      <main className="px-4 py-4 space-y-4 max-w-2xl mx-auto">
        {/* Header */}
        <div className="bg-white rounded-xl p-5 shadow-sm text-center space-y-2">
          <div className="w-16 h-16 rounded-full bg-gray-100 flex items-center justify-center text-2xl font-bold text-gray-600 mx-auto">
            {contact.name.charAt(0).toUpperCase()}
          </div>
          <h2 className="text-xl font-bold">{contact.name}</h2>
          <span className={`inline-block px-3 py-1 rounded-full text-xs font-medium ${typeBadge}`}>
            {contact.type}
          </span>
          {contact.phone && <p className="text-sm text-gray-500">{contact.phone}</p>}
          <BalanceBadge amount={contact.creditBalance} size="lg" />
        </div>

        {/* Actions */}
        <div className="grid grid-cols-4 gap-2">
          {[
            { icon: Bell, label: 'Reminder', cls: 'text-amber-600 bg-amber-50', fn: () => {} },
            { icon: Pencil, label: 'Edit', cls: 'text-primary-600 bg-primary-50', fn: () => {} },
            { icon: Phone, label: 'Call', cls: 'text-green-600 bg-green-50',
              fn: () => contact.phone && (window.location.href = `tel:${contact.phone}`) },
            { icon: MessageCircle, label: 'WhatsApp', cls: 'text-emerald-600 bg-emerald-50',
              fn: () => contact.phone && window.open(`https://wa.me/${contact.phone.replace(/\D/g, '')}`) },
          ].map(({ icon: Icon, label, cls, fn }) => (
            <button key={label} onClick={fn}
              className={`flex flex-col items-center gap-1 p-3 rounded-xl min-h-[44px] ${cls}`}>
              <Icon size={20} />
              <span className="text-xs font-medium">{label}</span>
            </button>
          ))}
        </div>

        {/* Transactions */}
        <div>
          <h3 className="font-semibold text-gray-800 mb-2">Transaction History</h3>
          {!txns?.data.length ? (
            <p className="text-sm text-gray-400 py-4 text-center">No transactions yet</p>
          ) : (
            <div className="space-y-2">
              {txns.data.map((t) => (
                <TransactionCard
                  key={t.id}
                  id={t.id}
                  type={t.type as any}
                  amount={t.amount}
                  contactName={t.contactName}
                  paymentMode={t.paymentMode || 'cash'}
                  createdAt={t.createdAt}
                  onClick={() => navigate(`/transactions/${t.id}`)}
                />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
