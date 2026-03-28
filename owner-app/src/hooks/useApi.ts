import { useQuery } from '@tanstack/react-query';
import { fetchDashboard } from '../api/dashboard';
import {
  fetchTransactions,
  fetchTransactionById,
  type TransactionFilters,
} from '../api/transactions';
import {
  fetchContacts,
  fetchContactById,
  type ContactFilters,
} from '../api/contacts';
import { fetchProducts, type ProductFilters } from '../api/products';
import {
  fetchDailyReport,
  fetchWeeklyReport,
  fetchMonthlyReport,
  fetchCreditReport,
} from '../api/reports';
import { fetchInvoices, type InvoiceFilters } from '../api/invoices';
import apiClient from '../api/client';

// ── Dashboard ──────────────────────────────────────────────

export function useOwnerDashboard() {
  return useQuery({
    queryKey: ['owner', 'dashboard'],
    queryFn: fetchDashboard,
    staleTime: 60_000, // 1 min
  });
}

// ── Transactions ───────────────────────────────────────────

export function useTransactions(filters?: TransactionFilters) {
  return useQuery({
    queryKey: ['owner', 'transactions', filters],
    queryFn: () => fetchTransactions(filters),
    staleTime: 30_000,
  });
}

export function useTransactionDetail(id: string | undefined) {
  return useQuery({
    queryKey: ['owner', 'transactions', id],
    queryFn: () => fetchTransactionById(id!),
    enabled: !!id,
  });
}

// ── Contacts ───────────────────────────────────────────────

export function useContacts(filters?: ContactFilters) {
  return useQuery({
    queryKey: ['owner', 'contacts', filters],
    queryFn: () => fetchContacts(filters),
    staleTime: 30_000,
  });
}

export function useContactDetail(id: string | undefined) {
  return useQuery({
    queryKey: ['owner', 'contacts', id],
    queryFn: () => fetchContactById(id!),
    enabled: !!id,
  });
}

// ── Products ───────────────────────────────────────────────

export function useProducts(filters?: ProductFilters) {
  return useQuery({
    queryKey: ['owner', 'products', filters],
    queryFn: () => fetchProducts(filters),
    staleTime: 30_000,
  });
}

// ── Reports ────────────────────────────────────────────────

export function useDailyReport(date: string) {
  return useQuery({
    queryKey: ['owner', 'reports', 'daily', date],
    queryFn: () => fetchDailyReport(date),
    enabled: !!date,
    staleTime: 5 * 60_000,
  });
}

export function useWeeklyReport(weekStart: string) {
  return useQuery({
    queryKey: ['owner', 'reports', 'weekly', weekStart],
    queryFn: () => fetchWeeklyReport(weekStart),
    enabled: !!weekStart,
    staleTime: 5 * 60_000,
  });
}

export function useMonthlyReport(month: string) {
  return useQuery({
    queryKey: ['owner', 'reports', 'monthly', month],
    queryFn: () => fetchMonthlyReport(month),
    enabled: !!month,
    staleTime: 5 * 60_000,
  });
}

export function useCreditReport() {
  return useQuery({
    queryKey: ['owner', 'reports', 'credit'],
    queryFn: fetchCreditReport,
    staleTime: 60_000,
  });
}

// ── Invoices ───────────────────────────────────────────────

export function useInvoices(filters?: InvoiceFilters) {
  return useQuery({
    queryKey: ['owner', 'invoices', filters],
    queryFn: () => fetchInvoices(filters),
    staleTime: 30_000,
  });
}

// ── Settings ───────────────────────────────────────────────

export interface OwnerSettings {
  businessName: string;
  phone: string;
  category?: string;
  address?: string;
  gstNumber?: string;
  logo?: string;
  invoicePrefix?: string;
  currency: string;
}

export function useSettings() {
  return useQuery({
    queryKey: ['owner', 'settings'],
    queryFn: async () => {
      const { data } = await apiClient.get<OwnerSettings>(
        '/api/v1/owner/settings'
      );
      return data;
    },
    staleTime: 5 * 60_000,
  });
}
