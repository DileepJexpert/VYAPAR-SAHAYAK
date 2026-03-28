import React from 'react';
import { Brain, Loader2 } from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  Legend,
} from 'recharts';
import Layout from '../components/Layout';
import StatsCard from '../components/StatsCard';
import LoadingSpinner from '../components/LoadingSpinner';
import { useLLMMetrics } from '../hooks/useApi';
import { formatNumber, formatCurrency } from '../utils/formatters';
import { CHART_COLORS, CHART_SERIES_COLORS } from '../utils/constants';

const PIE_COLORS = [CHART_COLORS.primary, CHART_COLORS.warning, CHART_COLORS.success, CHART_COLORS.info];

const LLMMetrics: React.FC = () => {
  const { data: metrics, isLoading, error } = useLLMMetrics();

  if (isLoading) {
    return (
      <Layout>
        <LoadingSpinner lines={8} />
      </Layout>
    );
  }

  if (error || !metrics) {
    return (
      <Layout>
        <div className="text-center py-16 text-red-600">Failed to load LLM metrics.</div>
      </Layout>
    );
  }

  const totalRequests = metrics.total_requests;
  const groqModel = metrics.requests_by_model.find((m) => m.model.toLowerCase().includes('groq'));
  const geminiModel = metrics.requests_by_model.find((m) => m.model.toLowerCase().includes('gemini'));
  const groqPct = groqModel && totalRequests > 0 ? ((groqModel.requests / totalRequests) * 100).toFixed(1) : '0.0';
  const geminiPct = geminiModel && totalRequests > 0 ? ((geminiModel.requests / totalRequests) * 100).toFixed(1) : '0.0';

  const modelUsageData = metrics.requests_by_model.map((m) => ({
    name: m.model,
    value: m.requests,
  }));

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Brain className="w-6 h-6" />
            LLM Metrics
          </h1>
          <p className="text-sm text-gray-500 mt-1">Performance and usage metrics for LLM providers</p>
        </div>

        {/* Stats Row */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard title="Total Calls" value={formatNumber(totalRequests)} />
          <StatsCard title="Groq %" value={`${groqPct}%`} />
          <StatsCard title="Gemini %" value={`${geminiPct}%`} />
          <StatsCard title="Avg Latency" value={`${metrics.avg_latency_ms.toFixed(0)}ms`} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Provider Usage Pie - Groq vs Gemini */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Provider Usage</h2>
            {modelUsageData.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={modelUsageData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    outerRadius={100}
                    label={({ name, percent }) => `${name} (${(percent * 100).toFixed(1)}%)`}
                  >
                    {modelUsageData.map((_, index) => (
                      <Cell key={`cell-${index}`} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-64 text-gray-400">No data available</div>
            )}
          </div>

          {/* Intent Distribution Bar */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Intent Distribution</h2>
            {metrics.daily_usage.length > 0 ? (
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={metrics.daily_usage}>
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="requests" fill={CHART_COLORS.primary} radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex items-center justify-center h-64 text-gray-400">No data available</div>
            )}
          </div>
        </div>

        {/* Model Breakdown Table */}
        <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Model Breakdown</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="bg-gray-50 text-gray-500 uppercase text-xs">
                <tr>
                  <th className="px-4 py-3 font-medium">Model</th>
                  <th className="px-4 py-3 font-medium">Requests</th>
                  <th className="px-4 py-3 font-medium">Tokens</th>
                  <th className="px-4 py-3 font-medium">Cost</th>
                  <th className="px-4 py-3 font-medium">Share</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {metrics.requests_by_model.map((model, i) => (
                  <tr key={model.model}>
                    <td className="px-4 py-3 font-medium text-gray-900">
                      <span className="flex items-center gap-2">
                        <span className="w-3 h-3 rounded-full inline-block" style={{ backgroundColor: CHART_SERIES_COLORS[i % CHART_SERIES_COLORS.length] }} />
                        {model.model}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-gray-700">{formatNumber(model.requests)}</td>
                    <td className="px-4 py-3 text-gray-700">{formatNumber(model.tokens)}</td>
                    <td className="px-4 py-3 text-gray-700">{formatCurrency(model.cost)}</td>
                    <td className="px-4 py-3 text-gray-700">{totalRequests > 0 ? `${((model.requests / totalRequests) * 100).toFixed(1)}%` : '0%'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default LLMMetrics;
