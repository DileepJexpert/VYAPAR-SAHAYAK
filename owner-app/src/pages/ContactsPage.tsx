import { useState, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { Users } from 'lucide-react';
import { useContacts } from '../hooks/useApi';
import { PAGE_SIZE } from '../utils/constants';
import TopBar from '../components/TopBar';
import SearchBar from '../components/SearchBar';
import ContactCard from '../components/ContactCard';
import EmptyState from '../components/EmptyState';

const FILTERS = [
  { key: '', label: 'All' },
  { key: 'customer', label: 'Customers' },
  { key: 'supplier', label: 'Suppliers' },
] as const;

const SORTS = [
  { label: 'Name', value: 'name' },
  { label: 'Balance \u2193', value: 'balance_desc' },
  { label: 'Balance \u2191', value: 'balance_asc' },
] as const;

export default function ContactsPage() {
  const navigate = useNavigate();
  const [search, setSearch] = useState('');
  const [filter, setFilter] = useState('');
  const [sort, setSort] = useState('name');
  const [page, setPage] = useState(1);

  const { data, isLoading } = useContacts({
    type: filter || undefined,
    search: search || undefined,
    page,
    limit: PAGE_SIZE,
  });

  const handleSearch = useCallback((v: string) => {
    setSearch(v);
    setPage(1);
  }, []);

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title="Contacts" />
      <main className="px-4 py-4 space-y-3 max-w-2xl mx-auto">
        <SearchBar placeholder="Search contacts..." onChange={handleSearch} />

        <div className="flex gap-2 overflow-x-auto pb-1 items-center">
          {FILTERS.map(({ key, label }) => (
            <button
              key={key}
              onClick={() => { setFilter(key); setPage(1); }}
              className={`min-h-[44px] px-4 rounded-full text-sm font-medium whitespace-nowrap ${
                filter === key ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-700'
              }`}
            >
              {label}
            </button>
          ))}
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="ml-auto h-11 px-3 rounded-lg border text-sm bg-white"
          >
            {SORTS.map((s) => (
              <option key={s.value} value={s.value}>{s.label}</option>
            ))}
          </select>
        </div>

        {isLoading ? (
          <div className="text-center py-12 text-gray-400">Loading...</div>
        ) : !data?.data.length ? (
          <EmptyState title="Koi contact nahi" description="WhatsApp par transaction karein" icon={Users} />
        ) : (
          <>
            <div className="space-y-2">
              {data.data.map((c) => (
                <ContactCard
                  key={c.id}
                  id={c.id}
                  name={c.name}
                  contactType={c.type}
                  runningBalance={c.creditBalance}
                  phoneNumber={c.phone}
                  onClick={() => navigate(`/contacts/${c.id}`)}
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
    </div>
  );
}
