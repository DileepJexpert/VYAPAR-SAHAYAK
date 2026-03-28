import { useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { Pencil, Trash2, MessageSquare } from 'lucide-react';
import { useTransactionDetail } from '../hooks/useApi';
import { updateTransaction, deleteTransaction } from '../api/transactions';
import { formatAmount } from '../utils/formatters';
import { formatDate } from '../utils/formatters';
import { TRANSACTION_TYPES, PAYMENT_MODES } from '../utils/constants';
import TopBar from '../components/TopBar';

export default function TransactionDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { data: txn, isLoading, refetch } = useTransactionDetail(id);

  const [editing, setEditing] = useState(false);
  const [editAmount, setEditAmount] = useState('');
  const [editDesc, setEditDesc] = useState('');
  const [confirmDelete, setConfirmDelete] = useState(false);

  if (isLoading) return <div className="min-h-screen bg-gray-50 flex items-center justify-center text-gray-400">Loading...</div>;
  if (!txn) return <div className="min-h-screen bg-gray-50 flex items-center justify-center text-gray-500">Not found</div>;

  const typeKey = txn.type.toLowerCase() as keyof typeof TRANSACTION_TYPES;
  const cfg = TRANSACTION_TYPES[typeKey] || TRANSACTION_TYPES.sale;
  const modeKey = (txn.paymentMode || 'cash') as keyof typeof PAYMENT_MODES;
  const mode = PAYMENT_MODES[modeKey] || PAYMENT_MODES.other;

  function openEdit() {
    setEditAmount(String(txn!.amount / 100));
    setEditDesc(txn!.description || '');
    setEditing(true);
  }

  async function saveEdit() {
    await updateTransaction(txn!.id, { amount: Number(editAmount) * 100, description: editDesc });
    setEditing(false);
    refetch();
  }

  async function handleDelete() {
    await deleteTransaction(txn!.id);
    navigate('/transactions', { replace: true });
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <TopBar title="Transaction Detail" showBack />
      <main className="px-4 py-4 max-w-2xl mx-auto space-y-4">
        <div className="bg-white rounded-xl p-5 shadow-sm text-center">
          <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${cfg.badgeColor}`}>
            {cfg.emoji} {cfg.label}
          </span>
          <p className={`text-3xl font-bold mt-3 ${cfg.color}`}>{formatAmount(txn.amount)}</p>
          <p className="text-sm text-gray-500 mt-1">{formatDate(txn.createdAt)}</p>
        </div>

        <div className="bg-white rounded-xl p-4 shadow-sm space-y-3 text-sm">
          {txn.contactName && (
            <div className="flex justify-between">
              <span className="text-gray-500">Contact</span>
              <Link to={`/contacts/${txn.contactId}`} className="text-primary-600 font-medium">{txn.contactName}</Link>
            </div>
          )}
          {txn.items?.map((item, i) => (
            <div key={i} className="flex justify-between">
              <span className="text-gray-500">{item.productName}</span>
              <span>{item.quantity} x {formatAmount(item.unitPrice)}</span>
            </div>
          ))}
          <div className="flex justify-between">
            <span className="text-gray-500">Payment</span>
            <span>{mode.emoji} {mode.label}</span>
          </div>
          {txn.description && (
            <div className="flex justify-between">
              <span className="text-gray-500">Description</span>
              <span className="text-right max-w-[60%]">{txn.description}</span>
            </div>
          )}
        </div>

        {/* Original WhatsApp text */}
        {txn.description && (
          <div className="bg-green-50 border border-green-200 rounded-xl p-4">
            <div className="flex items-center gap-2 mb-1 text-green-700 text-xs font-medium">
              <MessageSquare size={14} /> Original Message
            </div>
            <p className="text-sm text-green-800">{txn.description}</p>
          </div>
        )}

        {/* Actions */}
        <div className="flex gap-3">
          <button onClick={openEdit} className="flex-1 h-12 rounded-lg bg-primary-600 text-white font-medium flex items-center justify-center gap-2">
            <Pencil size={18} /> Edit
          </button>
          <button onClick={() => setConfirmDelete(true)} className="h-12 px-6 rounded-lg bg-red-100 text-red-600 font-medium flex items-center justify-center gap-2">
            <Trash2 size={18} /> Delete
          </button>
        </div>
      </main>

      {/* Edit Modal */}
      {editing && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-end sm:items-center justify-center p-4">
          <div className="bg-white w-full max-w-sm rounded-xl p-5 space-y-4">
            <h3 className="text-lg font-semibold">Edit Transaction</h3>
            <input type="number" value={editAmount} onChange={(e) => setEditAmount(e.target.value)}
              className="w-full h-12 rounded-lg bg-gray-100 px-4 text-lg" placeholder="Amount (Rs)" />
            <textarea value={editDesc} onChange={(e) => setEditDesc(e.target.value)}
              className="w-full rounded-lg bg-gray-100 px-4 py-3 text-sm" rows={3} placeholder="Description" />
            <div className="flex gap-3">
              <button onClick={() => setEditing(false)} className="flex-1 h-12 rounded-lg bg-gray-100 font-medium">Cancel</button>
              <button onClick={saveEdit} className="flex-1 h-12 rounded-lg bg-primary-600 text-white font-medium">Save</button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirm */}
      {confirmDelete && (
        <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4">
          <div className="bg-white w-full max-w-xs rounded-xl p-5 space-y-4 text-center">
            <p className="font-semibold text-lg">Delete this entry?</p>
            <p className="text-sm text-gray-500">Yeh action undo nahi hoga</p>
            <div className="flex gap-3">
              <button onClick={() => setConfirmDelete(false)} className="flex-1 h-12 rounded-lg bg-gray-100 font-medium">Cancel</button>
              <button onClick={handleDelete} className="flex-1 h-12 rounded-lg bg-red-600 text-white font-medium">Delete</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
