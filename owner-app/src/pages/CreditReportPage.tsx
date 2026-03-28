import { Bell } from 'lucide-react';
import { useCreditReport } from '../hooks/useApi';
import { formatAmount } from '../utils/formatters';
import TopBar from '../components/TopBar';
import EmptyState from '../components/EmptyState';

export default function CreditReportPage() {
  const { data, isLoading } = useCreditReport();

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <TopBar title="Udhar Report" showBack />
        <div className="flex items-center justify-center h-64 text-gray-400">Loading...</div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="min-h-screen bg-gray-50">
        <TopBar title="Udhar Report" showBack />
        <EmptyState title="No data" description="Credit report unavailable" />
      </div>
    );
  }

  const oweUs = data.entries.filter((e) => e.creditAmount > 0);
  const weOwe = data.entries.filter((e) => e.creditAmount < 0);
  const totalOweUs = oweUs.reduce((s, e) => s + e.creditAmount, 0);
  const totalWeOwe = Math.abs(weOwe.reduce((s, e) => s + e.creditAmount, 0));

  function sendReminder(phone?: string, name?: string) {
    if (phone) {
      const msg = encodeURIComponent(`Namaste ${name}, aapka payment pending hai. Kripya jaldi se jaldi payment karein.`);
      window.open(`https://wa.me/${phone.replace(/\D/g, '')}?text=${msg}`);
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 pb-20">
      <TopBar title="Udhar Report" showBack />
      <main className="px-4 py-4 space-y-6 max-w-2xl mx-auto">
        {/* Section 1: They owe us */}
        <section>
          <div className="flex justify-between items-center mb-3">
            <h2 className="font-semibold text-red-700">Jo humein dena hai</h2>
            <span className="text-sm font-bold text-red-600">{formatAmount(totalOweUs)}</span>
          </div>
          {oweUs.length === 0 ? (
            <p className="text-sm text-gray-400 text-center py-4">Koi pending nahi</p>
          ) : (
            <div className="space-y-2">
              {oweUs.map((e) => (
                <div key={e.contactId} className="bg-white rounded-lg p-3 shadow-sm flex items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm truncate">{e.contactName}</p>
                    <p className="text-xs text-gray-500">{e.daysPending} din se pending</p>
                  </div>
                  <span className="text-sm font-semibold text-red-600 flex-shrink-0">
                    {formatAmount(e.creditAmount)}
                  </span>
                  <button onClick={() => sendReminder(e.phone, e.contactName)}
                    className="min-w-[44px] min-h-[44px] flex items-center justify-center text-amber-600 bg-amber-50 rounded-lg">
                    <Bell size={18} />
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>

        {/* Section 2: We owe them */}
        <section>
          <div className="flex justify-between items-center mb-3">
            <h2 className="font-semibold text-blue-700">Jo humne dena hai</h2>
            <span className="text-sm font-bold text-blue-600">{formatAmount(totalWeOwe)}</span>
          </div>
          {weOwe.length === 0 ? (
            <p className="text-sm text-gray-400 text-center py-4">Koi pending nahi</p>
          ) : (
            <div className="space-y-2">
              {weOwe.map((e) => (
                <div key={e.contactId} className="bg-white rounded-lg p-3 shadow-sm flex items-center gap-3">
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm truncate">{e.contactName}</p>
                    <p className="text-xs text-gray-500">{e.daysPending} din se pending</p>
                  </div>
                  <span className="text-sm font-semibold text-blue-600 flex-shrink-0">
                    {formatAmount(Math.abs(e.creditAmount))}
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>
      </main>

      {/* Sabko Reminder */}
      {oweUs.length > 0 && (
        <div className="fixed bottom-0 inset-x-0 p-4 bg-white border-t z-40">
          <button
            onClick={() => oweUs.forEach((e) => sendReminder(e.phone, e.contactName))}
            className="w-full h-12 rounded-lg bg-amber-500 text-white font-semibold flex items-center justify-center gap-2"
          >
            <Bell size={18} /> Sabko Reminder Bhejo
          </button>
        </div>
      )}
    </div>
  );
}
