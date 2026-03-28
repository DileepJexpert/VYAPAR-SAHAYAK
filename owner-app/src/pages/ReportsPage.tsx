import { useState } from 'react';
import { useDailyReport, useMonthlyReport } from '../hooks/useApi';
import TopBar from '../components/TopBar';
import SummaryCard from '../components/SummaryCard';
import { formatAmount } from '../utils/formatters';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';

type Period = 'daily' | 'weekly' | 'monthly';

export default function ReportsPage() {
  const [period, setPeriod] = useState<Period>('daily');
  const today = new Date().toISOString().split('T')[0];
  const month = today.slice(0, 7);

  const { data: daily } = useDailyReport(today);
  const { data: monthly } = useMonthlyReport(month);

  const report = period === 'monthly' ? monthly : daily;

  return (
    <div>
      <TopBar title="Reports" />
      <div className="p-4 space-y-4">
        <div className="flex gap-2">
          {(['daily', 'monthly'] as Period[]).map((p) => (
            <button
              key={p}
              onClick={() => setPeriod(p)}
              className={`px-4 py-2 rounded-full text-sm font-medium ${period === p ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-700'}`}
            >
              {p === 'daily' ? 'Aaj' : 'Is Mahine'}
            </button>
          ))}
        </div>

        {report && (
          <div className="bg-white rounded-xl p-4 shadow-sm space-y-3">
            <h3 className="font-semibold text-gray-900">{report.date} Summary</h3>
            <div className="grid grid-cols-2 gap-3">
              <SummaryCard title="Bikri" value={report.total_sales} emoji="💰" />
              <SummaryCard title="Khareedari" value={report.total_purchases} emoji="🛒" />
              <SummaryCard title="Paisa Aaya" value={report.total_payments_in} emoji="💵" />
              <SummaryCard title="Paisa Diya" value={report.total_payments_out} emoji="💸" />
              <SummaryCard title="Kharcha" value={report.total_expenses} emoji="📝" />
              <SummaryCard title="Net" value={report.net_position} emoji="📈" />
            </div>
            <div className="text-center text-sm text-gray-500">
              {report.transaction_count} transactions
            </div>
          </div>
        )}

        <a
          href={`/api/v1/owner/export?format=csv`}
          className="block w-full text-center py-3 bg-gray-100 rounded-xl text-gray-700 font-medium"
        >
          📥 Download CSV
        </a>
      </div>
    </div>
  );
}
