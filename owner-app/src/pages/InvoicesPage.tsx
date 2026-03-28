import { useInvoices } from '../hooks/useApi';
import TopBar from '../components/TopBar';
import EmptyState from '../components/EmptyState';
import { formatAmount, formatDate } from '../utils/formatters';
import { Download, FileText } from 'lucide-react';

export default function InvoicesPage() {
  const { data, isLoading } = useInvoices();
  const invoices = data?.items ?? [];

  return (
    <div>
      <TopBar title="Invoices" />
      <div className="p-4 space-y-3">
        {isLoading ? (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => <div key={i} className="h-20 bg-gray-100 rounded-xl animate-pulse" />)}
          </div>
        ) : invoices.length === 0 ? (
          <EmptyState title="Koi invoice nahi" description="WhatsApp par 'bill bana do' bolein" icon={FileText} />
        ) : (
          invoices.map((inv: any) => (
            <div key={inv.id} className="bg-white rounded-xl p-4 shadow-sm flex items-center justify-between">
              <div>
                <p className="font-semibold text-gray-900">{inv.invoice_number}</p>
                <p className="text-sm text-gray-600">{inv.contact_name || 'No contact'}</p>
                <p className="text-xs text-gray-400">{formatDate(inv.created_at)}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className="font-bold text-gray-900">{formatAmount(inv.total_amount)}</span>
                <a
                  href={`/api/v1/owner/invoices/${inv.id}/pdf`}
                  target="_blank"
                  rel="noopener"
                  className="w-10 h-10 flex items-center justify-center bg-primary-50 rounded-lg text-primary-600"
                >
                  <Download size={18} />
                </a>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
