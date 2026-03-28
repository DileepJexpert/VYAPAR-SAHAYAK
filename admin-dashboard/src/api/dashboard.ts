import apiClient from './client';

export interface DashboardStats {
  total_businesses: number;
  active_businesses: number;
  total_messages: number;
  messages_today: number;
  total_revenue: number;
  monthly_revenue: number;
  active_users_24h: number;
  avg_response_time_ms: number;
  llm_cost_today: number;
  llm_cost_month: number;
  uptime_percentage: number;
  error_rate: number;
}

export interface RevenueDataPoint {
  date: string;
  revenue: number;
  subscriptions: number;
}

export interface LLMMetrics {
  total_requests: number;
  total_tokens: number;
  avg_latency_ms: number;
  cost_today: number;
  cost_this_month: number;
  requests_by_model: ModelUsage[];
  daily_usage: DailyLLMUsage[];
}

export interface ModelUsage {
  model: string;
  requests: number;
  tokens: number;
  cost: number;
}

export interface DailyLLMUsage {
  date: string;
  requests: number;
  tokens: number;
  cost: number;
}

export interface SystemHealthStatus {
  status: 'healthy' | 'degraded' | 'down';
  services: ServiceHealth[];
  last_checked: string;
}

export interface ServiceHealth {
  name: string;
  status: 'healthy' | 'degraded' | 'down';
  latency_ms: number;
  message: string;
}

export async function fetchDashboardStats(): Promise<DashboardStats> {
  const response = await apiClient.get<DashboardStats>('/api/v1/admin/dashboard/stats');
  return response.data;
}

export async function fetchRevenue(period: string = '30d'): Promise<RevenueDataPoint[]> {
  const response = await apiClient.get<RevenueDataPoint[]>('/api/v1/admin/dashboard/revenue', {
    params: { period },
  });
  return response.data;
}

export async function fetchLLMMetrics(): Promise<LLMMetrics> {
  const response = await apiClient.get<LLMMetrics>('/api/v1/admin/dashboard/llm-metrics');
  return response.data;
}

export async function fetchSystemHealth(): Promise<SystemHealthStatus> {
  const response = await apiClient.get<SystemHealthStatus>('/api/v1/admin/dashboard/system-health');
  return response.data;
}
