import apiClient from './client';
import type { PaginatedResponse } from './transactions';

export interface Contact {
  id: string;
  name: string;
  phone?: string;
  type: 'customer' | 'supplier' | 'both';
  email?: string;
  address?: string;
  gstNumber?: string;
  creditBalance: number;
  totalTransactions: number;
  createdAt: string;
  updatedAt: string;
}

export interface ContactFilters {
  type?: string;
  search?: string;
  page?: number;
  limit?: number;
}

export interface ContactCreatePayload {
  name: string;
  phone?: string;
  type: 'customer' | 'supplier' | 'both';
  email?: string;
  address?: string;
  gstNumber?: string;
}

/**
 * Fetch paginated contacts.
 */
export async function fetchContacts(
  filters?: ContactFilters
): Promise<PaginatedResponse<Contact>> {
  const { data } = await apiClient.get<PaginatedResponse<Contact>>(
    '/api/v1/owner/contacts',
    { params: filters }
  );
  return data;
}

/**
 * Fetch a single contact by ID.
 */
export async function fetchContactById(id: string): Promise<Contact> {
  const { data } = await apiClient.get<Contact>(
    `/api/v1/owner/contacts/${id}`
  );
  return data;
}

/**
 * Create a new contact.
 */
export async function createContact(
  payload: ContactCreatePayload
): Promise<Contact> {
  const { data } = await apiClient.post<Contact>(
    '/api/v1/owner/contacts',
    payload
  );
  return data;
}

/**
 * Update a contact.
 */
export async function updateContact(
  id: string,
  payload: Partial<ContactCreatePayload>
): Promise<Contact> {
  const { data } = await apiClient.put<Contact>(
    `/api/v1/owner/contacts/${id}`,
    payload
  );
  return data;
}

/**
 * Delete a contact.
 */
export async function deleteContact(id: string): Promise<void> {
  await apiClient.delete(`/api/v1/owner/contacts/${id}`);
}
