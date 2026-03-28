import { useQuery, UseQueryResult } from '@tanstack/react-query';
import {
  fetchDashboardStats,
  fetchRevenue,
  fetchLLMMetrics,
  fetchSystemHealth,
  DashboardStats,
  RevenueDataPoint,
  LLMMetrics,
  SystemHealthStatus,
} from '../api/dashboard';
import {
  fetchBusinesses,
  fetchBusinessDetail,
  BusinessListParams,
  Business,
  BusinessDetail,
  PaginatedResponse,
} from '../api/businesses';
import {
  fetchMessages,
  MessageListParams,
  Message,
} from '../api/messages';
import { STALE_TIMES } from '../utils/constants';

export function useDashboardStats(): UseQueryResult<DashboardStats> {
  return useQuery({
    queryKey: ['dashboard', 'stats'],
    queryFn: fetchDashboardStats,
    staleTime: STALE_TIMES.dashboard,
    refetchInterval: 30_000,
  });
}

export function useBusinesses(
  params: BusinessListParams = {},
): UseQueryResult<PaginatedResponse<Business>> {
  return useQuery({
    queryKey: ['businesses', params],
    queryFn: () => fetchBusinesses(params),
    staleTime: STALE_TIMES.lists,
  });
}

export function useBusinessDetail(
  id: string,
): UseQueryResult<BusinessDetail> {
  return useQuery({
    queryKey: ['businesses', id],
    queryFn: () => fetchBusinessDetail(id),
    staleTime: STALE_TIMES.detail,
    enabled: !!id,
  });
}

export function useMessages(
  params: MessageListParams = {},
): UseQueryResult<PaginatedResponse<Message>> {
  return useQuery({
    queryKey: ['messages', params],
    queryFn: () => fetchMessages(params),
    staleTime: STALE_TIMES.lists,
  });
}

export function useLLMMetrics(): UseQueryResult<LLMMetrics> {
  return useQuery({
    queryKey: ['llm-metrics'],
    queryFn: fetchLLMMetrics,
    staleTime: STALE_TIMES.metrics,
  });
}

export function useRevenue(
  period: string = '30d',
): UseQueryResult<RevenueDataPoint[]> {
  return useQuery({
    queryKey: ['revenue', period],
    queryFn: () => fetchRevenue(period),
    staleTime: STALE_TIMES.dashboard,
  });
}

export function useSystemHealth(): UseQueryResult<SystemHealthStatus> {
  return useQuery({
    queryKey: ['system-health'],
    queryFn: fetchSystemHealth,
    staleTime: STALE_TIMES.health,
    refetchInterval: 10_000,
  });
}
