import apiClient from './client';

export interface Transaction {
  id: string;
  type: string;
  amount: number;
  contactId?: string;
  contactName?: string;
  description?: string;
  paymentMode?: string;
  items?: TransactionItem[];
  createdAt: string;
  updatedAt: string;
}

export interface TransactionItem {
  productId?: string;
  productName: string;
  quantity: number;
  unitPrice: number;
  total: number;
}

export interface TransactionFilters {
  type?: string;
  contactId?: string;
  startDate?: string;
  endDate?: string;
  search?: string;
  page?: number;
  limit?: number;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
}

export interface TransactionCreatePayload {
  type: string;
  amount: number;
  contactId?: string;
  description?: string;
  paymentMode?: string;
  items?: Omit<TransactionItem, 'total'>[];
}

/**
 * Fetch paginated transactions with optional filters.
 */
export async function fetchTransactions(
  filters?: TransactionFilters
): Promise<PaginatedResponse<Transaction>> {
  const { data } = await apiClient.get<PaginatedResponse<Transaction>>(
    '/api/v1/owner/transactions',
    { params: filters }
  );
  return data;
}

/**
 * Fetch a single transaction by ID.
 */
export async function fetchTransactionById(
  id: string
): Promise<Transaction> {
  const { data } = await apiClient.get<Transaction>(
    `/api/v1/owner/transactions/${id}`
  );
  return data;
}

/**
 * Update a transaction.
 */
export async function updateTransaction(
  id: string,
  payload: Partial<TransactionCreatePayload>
): Promise<Transaction> {
  const { data } = await apiClient.put<Transaction>(
    `/api/v1/owner/transactions/${id}`,
    payload
  );
  return data;
}

/**
 * Delete a transaction.
 */
export async function deleteTransaction(id: string): Promise<void> {
  await apiClient.delete(`/api/v1/owner/transactions/${id}`);
}
