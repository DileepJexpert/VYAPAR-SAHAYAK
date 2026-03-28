import apiClient from './client';
import type { PaginatedResponse } from './transactions';

export interface Invoice {
  id: string;
  invoiceNumber: string;
  transactionId: string;
  contactName: string;
  amount: number;
  status: 'draft' | 'sent' | 'paid' | 'cancelled';
  issuedAt: string;
  dueDate?: string;
  pdfUrl?: string;
  createdAt: string;
}

export interface InvoiceFilters {
  status?: string;
  search?: string;
  page?: number;
  limit?: number;
}

/**
 * Fetch paginated invoices.
 */
export async function fetchInvoices(
  filters?: InvoiceFilters
): Promise<PaginatedResponse<Invoice>> {
  const { data } = await apiClient.get<PaginatedResponse<Invoice>>(
    '/api/v1/owner/invoices',
    { params: filters }
  );
  return data;
}

/**
 * Fetch a single invoice by ID.
 */
export async function fetchInvoiceById(id: string): Promise<Invoice> {
  const { data } = await apiClient.get<Invoice>(
    `/api/v1/owner/invoices/${id}`
  );
  return data;
}

/**
 * Download invoice PDF as a Blob.
 */
export async function downloadInvoicePdf(id: string): Promise<Blob> {
  const { data } = await apiClient.get(`/api/v1/owner/invoices/${id}/pdf`, {
    responseType: 'blob',
  });
  return data;
}

/**
 * Helper: trigger browser download for an invoice PDF.
 */
export async function saveInvoicePdf(
  id: string,
  fileName?: string
): Promise<void> {
  const blob = await downloadInvoicePdf(id);
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = fileName || `invoice-${id}.pdf`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}
