import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTransactions } from '../hooks/useApi';
import { PAGE_SIZE } from '../utils/constants';
import TopBar from '../components/TopBar';
import BottomNav from '../components/BottomNav';
import DateFilter from '../components/DateFilter';
import SearchBar from '../components/SearchBar';
import TransactionCard from '../components/TransactionCard';
import EmptyState from '../components/EmptyState';

const TYPE_PILLS = [
  { key: '', label: 'All' },
  { key: 'SALE', label: 'Sale' },
  { key: 'PURCHASE', label: 'Purchase' },
  { key: 'PAYMENT_IN', label: 'Payment In' },
  { key: 'PAYMENT_OUT', label: 'Payment Out' },
  { key: 'EXPENSE', label: 'Expense' },
] as const;

export default function Transactions() {
  const navigate = useNavigate();
  const [type, setType] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [dateRange, setDateRange] = useState<{ from?: string; to?: string }>({});

  const { data, isLoading } = useTransactions({
    type: type || undefined,
    search: search || undefined,
    startDate: dateRange.from,
    endDate: dateRange.to,
    page,
    limit: PAGE_SIZE,
  });

  const handleDateChange = useCallback((from: Date, to: Date) => {
    setDateRange({ from: from.toISOString(), to: to.toISOString() });
    setPage(1);
  }, []);

  const handleSearch = useCallback((v: string) => { setSearch(v); setPage(1); }, []);

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title="Entries" />

      <main className="px-4 py-4 space-y-3 max-w-2xl mx-auto">
        <DateFilter onChange={handleDateChange} />

        {/* Type pills */}
        <div className="flex gap-2 overflow-x-auto pb-1">
          {TYPE_PILLS.map(({ key, label }) => (
            <button
              key={key}
              onClick={() => { setType(key); setPage(1); }}
              className={`min-h-[44px] px-4 rounded-full text-sm font-medium whitespace-nowrap ${
                type === key ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-700'
              }`}
            >
              {label}
            </button>
          ))}
        </div>

        <SearchBar placeholder="Search transactions..." onChange={handleSearch} />

        {isLoading ? (
          <div className="text-center py-12 text-gray-400">Loading...</div>
        ) : !data?.data.length ? (
          <EmptyState title="No entries" description="Koi entry nahi mili" />
        ) : (
          <>
            <div className="space-y-2">
              {data.data.map((t) => (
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

            {data.page < data.totalPages && (
              <button
                onClick={() => setPage((p) => p + 1)}
                className="w-full h-12 rounded-lg bg-gray-100 text-gray-700 font-medium text-sm"
              >
                Aur dekhein
              </button>
            )}
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
