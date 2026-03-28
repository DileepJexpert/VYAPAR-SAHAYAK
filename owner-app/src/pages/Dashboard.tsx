import { Link, useNavigate } from 'react-router-dom';
import { AlertTriangle } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { useOwnerDashboard } from '../hooks/useApi';
import { formatAmount } from '../utils/formatters';
import TopBar from '../components/TopBar';
import BottomNav from '../components/BottomNav';
import SummaryCard from '../components/SummaryCard';
import TransactionCard from '../components/TransactionCard';
import EmptyState from '../components/EmptyState';

export default function Dashboard() {
  const { business } = useAuth();
  const { data, isLoading } = useOwnerDashboard();
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title={`Namaste, ${business?.name || 'Shop Owner'}`} />

      <main className="px-4 py-4 space-y-4 max-w-2xl mx-auto">
        {isLoading ? (
          <div className="text-center py-12 text-gray-400">Loading...</div>
        ) : !data ? (
          <EmptyState title="No data" description="Dashboard data unavailable" />
        ) : (
          <>
            {/* Summary Cards */}
            <div className="grid grid-cols-2 gap-3">
              <SummaryCard title="Bikri" emoji="💰" value={data.todaySales} subtitle="Aaj ki bikri" />
              <SummaryCard title="Paisa Aaya" emoji="📥" value={data.totalDebit} subtitle="Total received" />
              <SummaryCard title="Kharcha" emoji="💸" value={data.todayExpenses} subtitle="Aaj ka kharcha" />
              <SummaryCard title="Net" emoji="📊" value={data.todayProfit} subtitle="Aaj ka fayda" />
            </div>

            {/* Outstanding Credit */}
            {data.totalCredit > 0 && (
              <Link to="/credit-report" className="block bg-red-50 border border-red-200 rounded-xl p-4">
                <p className="text-sm text-red-600 font-medium">Udhar Baaki</p>
                <p className="text-xl font-bold text-red-700 mt-1">{formatAmount(data.totalCredit)}</p>
                <p className="text-xs text-red-500 mt-1">Poori report dekhein &rarr;</p>
              </Link>
            )}

            {/* Low Stock Alerts */}
            {data.topProducts?.some((p) => p.quantity <= 5) && (
              <div className="bg-amber-50 border border-amber-200 rounded-xl p-4">
                <div className="flex items-center gap-2 mb-2">
                  <AlertTriangle size={18} className="text-amber-600" />
                  <span className="text-sm font-medium text-amber-700">Low Stock Alert</span>
                </div>
                {data.topProducts.filter((p) => p.quantity <= 5).map((p) => (
                  <p key={p.name} className="text-xs text-amber-600">{p.name}: {p.quantity} left</p>
                ))}
              </div>
            )}

            {/* Recent Transactions */}
            <div>
              <div className="flex justify-between items-center mb-2">
                <h2 className="text-base font-semibold text-gray-800">Recent Entries</h2>
                <Link to="/transactions" className="text-sm text-primary-600 font-medium">Sab dekhein</Link>
              </div>
              <div className="space-y-2">
                {data.recentTransactions.slice(0, 5).map((t) => (
                  <TransactionCard
                    key={t.id}
                    id={t.id}
                    type={t.type as any}
                    amount={t.amount}
                    contactName={t.contactName}
                    paymentMode="cash"
                    createdAt={t.createdAt}
                    onClick={() => navigate(`/transactions/${t.id}`)}
                  />
                ))}
              </div>
            </div>
          </>
        )}
      </main>

      <BottomNav />
    </div>
  );
}
