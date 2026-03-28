import apiClient from './client';

export interface DailyReport {
  date: string;
  totalSales: number;
  totalExpenses: number;
  netProfit: number;
  transactionCount: number;
  breakdown: { type: string; amount: number; count: number }[];
  hourlyTrend: { hour: number; sales: number; expenses: number }[];
}

export interface WeeklyReport {
  weekStart: string;
  weekEnd: string;
  totalSales: number;
  totalExpenses: number;
  netProfit: number;
  dailyBreakdown: {
    date: string;
    sales: number;
    expenses: number;
    profit: number;
  }[];
  topProducts: { name: string; quantity: number; revenue: number }[];
}

export interface MonthlyReport {
  month: string;
  totalSales: number;
  totalExpenses: number;
  netProfit: number;
  weeklyBreakdown: {
    week: number;
    sales: number;
    expenses: number;
    profit: number;
  }[];
  categoryBreakdown: { category: string; amount: number }[];
}

export interface CreditReportEntry {
  contactId: string;
  contactName: string;
  phone?: string;
  creditAmount: number;
  lastTransactionDate: string;
  daysPending: number;
}

export interface CreditReport {
  totalCredit: number;
  entries: CreditReportEntry[];
}

/**
 * Fetch daily report for a given date (YYYY-MM-DD).
 */
export async function fetchDailyReport(date: string): Promise<DailyReport> {
  const { data } = await apiClient.get<DailyReport>(
    '/api/v1/owner/reports/daily',
    { params: { date } }
  );
  return data;
}

/**
 * Fetch weekly report for a given week start (YYYY-MM-DD).
 */
export async function fetchWeeklyReport(
  weekStart: string
): Promise<WeeklyReport> {
  const { data } = await apiClient.get<WeeklyReport>(
    '/api/v1/owner/reports/weekly',
    { params: { weekStart } }
  );
  return data;
}

/**
 * Fetch monthly report for a given month (YYYY-MM).
 */
export async function fetchMonthlyReport(
  month: string
): Promise<MonthlyReport> {
  const { data } = await apiClient.get<MonthlyReport>(
    '/api/v1/owner/reports/monthly',
    { params: { month } }
  );
  return data;
}

/**
 * Fetch credit/udhari report.
 */
export async function fetchCreditReport(): Promise<CreditReport> {
  const { data } = await apiClient.get<CreditReport>(
    '/api/v1/owner/reports/credit'
  );
  return data;
}
