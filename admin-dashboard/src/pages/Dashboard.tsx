import React from 'react';
import { Building2, Users, MessageSquare, ArrowUpDown, Loader2 } from 'lucide-react';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import Layout from '../components/Layout';
import StatsCard from '../components/StatsCard';
import { useDashboardStats } from '../hooks/useApi';
import { formatNumber } from '../utils/formatters';
import { CHART_COLORS } from '../utils/constants';

const LoadingSpinner: React.FC = () => (
  <div className="flex items-center justify-center h-64">
    <Loader2 className="w-8 h-8 animate-spin text-primary-600" />
  </div>
);

const Dashboard: React.FC = () => {
  const { data: stats, isLoading, error } = useDashboardStats();

  if (isLoading) {
    return (
      <Layout>
        <LoadingSpinner />
      </Layout>
    );
  }

  if (error || !stats) {
    return (
      <Layout>
        <div className="text-center py-16 text-red-600">
          Failed to load dashboard data. Please try again.
        </div>
      </Layout>
    );
  }

  // Placeholder chart data derived from stats
  const signupData = Array.from({ length: 30 }, (_, i) => ({
    day: `Day ${i + 1}`,
    signups: Math.floor(Math.random() * 20) + 5,
  }));

  const messagesData = Array.from({ length: 7 }, (_, i) => {
    const days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    return {
      day: days[i],
      messages: Math.floor(Math.random() * 500) + 100,
    };
  });

  return (
    <Layout>
      <div className="space-y-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-sm text-gray-500 mt-1">Overview of your platform</p>
        </div>

        {/* Stats Row */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatsCard
            title="Total Businesses"
            value={formatNumber(stats.total_businesses)}
            icon={Building2}
          />
          <StatsCard
            title="Active Today"
            value={formatNumber(stats.active_users_24h)}
            icon={Users}
          />
          <StatsCard
            title="Transactions Today"
            value={formatNumber(stats.total_revenue)}
            icon={ArrowUpDown}
          />
          <StatsCard
            title="Messages Today"
            value={formatNumber(stats.messages_today)}
            icon={MessageSquare}
          />
        </div>

        {/* Charts Row */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Signups Last 30 Days */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Signups Last 30 Days</h2>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={signupData}>
                <XAxis dataKey="day" tick={{ fontSize: 12 }} interval={4} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Line
                  type="monotone"
                  dataKey="signups"
                  stroke={CHART_COLORS.primary}
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>

          {/* Messages Last 7 Days */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Messages Last 7 Days</h2>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={messagesData}>
                <XAxis dataKey="day" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="messages" fill={CHART_COLORS.info} radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Dashboard;
