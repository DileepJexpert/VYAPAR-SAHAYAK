import { useNavigate } from 'react-router-dom';
import { useCreditReport } from '../hooks/useApi';
import TopBar from '../components/TopBar';
import BalanceBadge from '../components/BalanceBadge';
import EmptyState from '../components/EmptyState';
import { formatAmount } from '../utils/formatters';
import { Bell } from 'lucide-react';

export default function CreditReportPage() {
  const navigate = useNavigate();
  const { data, isLoading } = useCreditReport();

  if (isLoading) {
    return (
      <div>
        <TopBar title="Udhar Report" showBack />
        <div className="p-4 space-y-3">
          {[1, 2, 3].map((i) => <div key={i} className="h-16 bg-gray-100 rounded-xl animate-pulse" />)}
        </div>
      </div>
    );
  }

  return (
    <div>
      <TopBar title="Udhar Report" showBack />
      <div className="p-4 space-y-4">
        {/* Customers who owe */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <h3 className="font-semibold text-red-700">🔴 Jo humein dena hai</h3>
            <span className="text-sm font-bold text-red-600">{formatAmount(data?.total_receivable ?? 0)}</span>
          </div>
          {data?.customers_who_owe?.length ? (
            <div className="space-y-2">
              {data.customers_who_owe.map((c: any) => (
                <div
                  key={c.contact_id}
                  onClick={() => navigate(`/contacts/${c.contact_id}`)}
                  className="flex items-center justify-between bg-white p-3 rounded-xl shadow-sm cursor-pointer"
                >
                  <div>
                    <p className="font-medium text-gray-900">{c.name}</p>
                    {c.phone && <p className="text-xs text-gray-500">{c.phone}</p>}
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-red-600 font-semibold">{formatAmount(c.balance)}</span>
                    <Bell size={16} className="text-gray-400" />
                  </div>
                </div>
              ))}
            </div>
          ) : <EmptyState title="Kisi ka udhar nahi" description="" />}
        </div>

        {/* Suppliers we owe */}
        {data?.suppliers_we_owe?.length > 0 && (
          <div>
            <div className="flex items-center justify-between mb-2">
              <h3 className="font-semibold text-blue-700">🔵 Jo humein dena hai</h3>
              <span className="text-sm font-bold text-blue-600">{formatAmount(data.total_payable)}</span>
            </div>
            <div className="space-y-2">
              {data.suppliers_we_owe.map((c: any) => (
                <div
                  key={c.contact_id}
                  onClick={() => navigate(`/contacts/${c.contact_id}`)}
                  className="flex items-center justify-between bg-white p-3 rounded-xl shadow-sm cursor-pointer"
                >
                  <p className="font-medium text-gray-900">{c.name}</p>
                  <span className="text-blue-600 font-semibold">{formatAmount(Math.abs(c.balance))}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
