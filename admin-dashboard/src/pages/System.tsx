import React from 'react';
import { Activity, CheckCircle2, AlertTriangle, XCircle, Loader2 } from 'lucide-react';
import Layout from '../components/Layout';
import { useSystemHealth } from '../hooks/useApi';
import { formatRelativeTime, formatNumber } from '../utils/formatters';

type HealthStatus = 'healthy' | 'degraded' | 'down';

const STATUS_CONFIG: Record<HealthStatus, { icon: typeof CheckCircle2; color: string; bg: string; label: string }> = {
  healthy: { icon: CheckCircle2, color: 'text-green-600', bg: 'bg-green-50', label: 'Healthy' },
  degraded: { icon: AlertTriangle, color: 'text-amber-600', bg: 'bg-amber-50', label: 'Degraded' },
  down: { icon: XCircle, color: 'text-red-600', bg: 'bg-red-50', label: 'Down' },
};

const System: React.FC = () => {
  const { data: health, isLoading, error } = useSystemHealth();

  if (isLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
        </div>
      </Layout>
    );
  }

  if (error || !health) {
    return (
      <Layout>
        <div className="text-center py-16 text-red-600">Failed to load system health.</div>
      </Layout>
    );
  }

  const overallConfig = STATUS_CONFIG[health.status];
  const OverallIcon = overallConfig.icon;

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">System Health</h1>
          <p className="text-sm text-gray-500 mt-1">
            Last checked {formatRelativeTime(health.last_checked)}
          </p>
        </div>

        {/* Overall Status Banner */}
        <div className={`rounded-xl border p-6 flex items-center gap-4 ${overallConfig.bg}`}>
          <OverallIcon className={`w-8 h-8 ${overallConfig.color}`} />
          <div>
            <p className="text-lg font-semibold text-gray-900">Overall Status: {overallConfig.label}</p>
            <p className="text-sm text-gray-600">
              {health.services.filter((s) => s.status === 'healthy').length} of {health.services.length} services healthy
            </p>
          </div>
        </div>

        {/* Service Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {health.services.map((service) => {
            const config = STATUS_CONFIG[service.status];
            const ServiceIcon = config.icon;

            return (
              <div
                key={service.name}
                className="bg-white rounded-xl shadow-sm border border-gray-200 p-5"
              >
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold text-gray-900">{service.name}</h3>
                  <div className={`p-1.5 rounded-lg ${config.bg}`}>
                    <ServiceIcon className={`w-4 h-4 ${config.color}`} />
                  </div>
                </div>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-500">Status</span>
                    <span className={`font-medium ${config.color}`}>{config.label}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-500">Latency</span>
                    <span className="text-gray-900 flex items-center gap-1">
                      <Activity className="w-3.5 h-3.5 text-gray-400" />
                      {formatNumber(service.latency_ms)} ms
                    </span>
                  </div>
                  {service.message && (
                    <p className="text-gray-500 pt-1 border-t border-gray-100">{service.message}</p>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </Layout>
  );
};

export default System;
