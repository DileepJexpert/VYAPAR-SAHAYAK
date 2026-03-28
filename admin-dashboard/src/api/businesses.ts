import apiClient from './client';

export interface Business {
  id: string;
  name: string;
  owner_name: string;
  phone: string;
  email: string;
  status: string;
  plan: string;
  created_at: string;
  last_active: string;
  message_count: number;
  monthly_revenue: number;
}

export interface BusinessDetail extends Business {
  address: string;
  gstin: string;
  category: string;
  subscription_start: string;
  subscription_end: string;
  total_messages: number;
  total_revenue: number;
  notes: string;
}

export interface BusinessListParams {
  page?: number;
  page_size?: number;
  search?: string;
  status?: string;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export async function fetchBusinesses(
  params: BusinessListParams = {},
): Promise<PaginatedResponse<Business>> {
  const response = await apiClient.get<PaginatedResponse<Business>>(
    '/api/v1/admin/businesses',
    { params },
  );
  return response.data;
}

export async function fetchBusinessDetail(id: string): Promise<BusinessDetail> {
  const response = await apiClient.get<BusinessDetail>(`/api/v1/admin/businesses/${id}`);
  return response.data;
}
