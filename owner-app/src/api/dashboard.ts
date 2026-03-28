import apiClient from './client';

export interface DashboardSummary {
  todaySales: number;
  todayExpenses: number;
  todayProfit: number;
  totalCredit: number;
  totalDebit: number;
  weeklyTrend: { date: string; sales: number; expenses: number }[];
  recentTransactions: {
    id: string;
    type: string;
    amount: number;
    contactName: string;
    description: string;
    createdAt: string;
  }[];
  topProducts: { name: string; quantity: number; revenue: number }[];
}

/**
 * Fetch owner dashboard summary.
 */
export async function fetchDashboard(): Promise<DashboardSummary> {
  const { data } = await apiClient.get<DashboardSummary>(
    '/api/v1/owner/dashboard'
  );
  return data;
}
