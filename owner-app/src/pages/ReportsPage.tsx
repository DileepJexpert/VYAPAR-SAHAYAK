import { useState } from 'react';
import { Download } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { useDailyReport, useWeeklyReport, useMonthlyReport } from '../hooks/useApi';
import { formatAmount } from '../utils/formatters';
import TopBar from '../components/TopBar';
import SummaryCard from '../components/SummaryCard';
import { startOfWeek } from 'date-fns';

type Period = 'today' | 'week' | 'month';

export default function ReportsPage() {
  const [period, setPeriod] = useState<Period>('today');
  const today = new Date().toISOString().split('T')[0];
  const weekStart = startOfWeek(new Date(), { weekStartsOn: 1 }).toISOString().split('T')[0];
  const month = today.slice(0, 7);

  const { data: daily } = useDailyReport(today);
  const { data: weekly } = useWeeklyReport(weekStart);
  const { data: monthly } = useMonthlyReport(month);

  const chartData = period === 'today'
    ? daily?.hourlyTrend?.map((h) => ({ name: `${h.hour}h`, sales: h.sales / 100, expenses: h.expenses / 100 }))
    : period === 'week'
      ? weekly?.dailyBreakdown?.map((d) => ({ name: d.date.slice(5), sales: d.sales / 100, expenses: d.expenses / 100 }))
      : monthly?.weeklyBreakdown?.map((w) => ({ name: `W${w.week}`, sales: w.sales / 100, expenses: w.expenses / 100 }));

  const totals = period === 'today'
    ? daily && { sales: daily.totalSales, expenses: daily.totalExpenses, net: daily.netProfit, count: daily.transactionCount }
    : period === 'week'
      ? weekly && { sales: weekly.totalSales, expenses: weekly.totalExpenses, net: weekly.netProfit, count: 0 }
      : monthly && { sales: monthly.totalSales, expenses: monthly.totalExpenses, net: monthly.netProfit, count: 0 };

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title="Reports" />
      <main className="px-4 py-4 space-y-4 max-w-2xl mx-auto">
        {/* Period pills */}
        <div className="flex gap-2">
          {([['today', 'Aaj'], ['week', 'Is Hafte'], ['month', 'Is Mahine']] as const).map(([key, label]) => (
            <button key={key} onClick={() => setPeriod(key)}
              className={`min-h-[44px] px-4 rounded-full text-sm font-medium ${
                period === key ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-700'
              }`}>
              {label}
            </button>
          ))}
        </div>

        {/* Summary */}
        {totals && (
          <div className="grid grid-cols-2 gap-3">
            <SummaryCard title="Bikri" value={totals.sales} emoji="💰" />
            <SummaryCard title="Kharcha" value={totals.expenses} emoji="💸" />
            <SummaryCard title="Net Profit" value={totals.net} emoji="📊" />
            {totals.count > 0 && <SummaryCard title="Entries" value={totals.count * 100} subtitle={`${totals.count} transactions`} />}
          </div>
        )}

        {/* Bar chart */}
        {chartData && chartData.length > 0 && (
          <div className="bg-white rounded-xl p-4 shadow-sm">
            <h3 className="text-sm font-semibold text-gray-700 mb-3">Daily Sales</h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData}>
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="sales" fill="#16a34a" radius={[4, 4, 0, 0]} />
                <Bar dataKey="expenses" fill="#dc2626" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Download */}
        <a href="/api/v1/owner/export?format=csv" download
          className="flex items-center justify-center gap-2 w-full h-12 rounded-lg bg-gray-100 text-gray-700 font-medium">
          <Download size={18} /> Download CSV
        </a>
      </main>
    </div>
  );
}
