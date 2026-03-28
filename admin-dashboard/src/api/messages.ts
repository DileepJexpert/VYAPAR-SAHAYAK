import apiClient from './client';
import { PaginatedResponse } from './businesses';

export interface Message {
  id: string;
  business_id: string;
  business_name: string;
  phone: string;
  direction: 'inbound' | 'outbound';
  content: string;
  message_type: string;
  status: string;
  created_at: string;
  tokens_used: number;
  response_time_ms: number;
}

export interface MessageListParams {
  page?: number;
  page_size?: number;
  business_id?: string;
  direction?: 'inbound' | 'outbound';
  start_date?: string;
  end_date?: string;
  search?: string;
}

export async function fetchMessages(
  params: MessageListParams = {},
): Promise<PaginatedResponse<Message>> {
  const response = await apiClient.get<PaginatedResponse<Message>>(
    '/api/v1/admin/messages',
    { params },
  );
  return response.data;
}
