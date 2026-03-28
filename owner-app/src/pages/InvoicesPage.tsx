import { useState } from 'react';
import { Download, FileText } from 'lucide-react';
import { useInvoices } from '../hooks/useApi';
import { saveInvoicePdf } from '../api/invoices';
import { formatAmount, formatDate } from '../utils/formatters';
import { PAGE_SIZE } from '../utils/constants';
import TopBar from '../components/TopBar';
import EmptyState from '../components/EmptyState';

const STATUS_CLS: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-600',
  sent: 'bg-blue-100 text-blue-700',
  paid: 'bg-green-100 text-green-700',
  cancelled: 'bg-red-100 text-red-700',
};

export default function InvoicesPage() {
  const [page, setPage] = useState(1);
  const { data, isLoading } = useInvoices({ page, limit: PAGE_SIZE });

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title="Invoices" />
      <main className="px-4 py-4 space-y-3 max-w-2xl mx-auto">
        {isLoading ? (
          <div className="text-center py-12 text-gray-400">Loading...</div>
        ) : !data?.data.length ? (
          <EmptyState title="Koi invoice nahi" description="Transactions se invoices banaein" icon={FileText} />
        ) : (
          <>
            <div className="space-y-2">
              {data.data.map((inv) => (
                <div key={inv.id} className="bg-white rounded-lg p-4 shadow-sm">
                  <div className="flex justify-between items-start">
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center gap-2">
                        <span className="font-semibold text-sm">#{inv.invoiceNumber}</span>
                        <span className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${STATUS_CLS[inv.status] || STATUS_CLS.draft}`}>
                          {inv.status}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mt-1 truncate">{inv.contactName}</p>
                      <p className="text-xs text-gray-400 mt-0.5">{formatDate(inv.issuedAt)}</p>
                    </div>
                    <div className="text-right flex-shrink-0 ml-3">
                      <p className="font-bold text-base">{formatAmount(inv.amount)}</p>
                      <button
                        onClick={() => saveInvoicePdf(inv.id, `invoice-${inv.invoiceNumber}.pdf`)}
                        className="mt-2 min-w-[44px] min-h-[44px] inline-flex items-center justify-center text-primary-600 bg-primary-50 rounded-lg"
                        aria-label="Download PDF"
                      >
                        <Download size={18} />
                      </button>
                    </div>
                  </div>
                </div>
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
