import React, { useState } from 'react';
import { MessageSquare, Search, ChevronLeft, ChevronRight, Loader2 } from 'lucide-react';
import Layout from '../components/Layout';
import { useMessages } from '../hooks/useApi';
import { formatDateTime, truncateText, formatNumber } from '../utils/formatters';
import { MESSAGE_DIRECTION, PAGINATION } from '../utils/constants';
import type { MessageListParams } from '../api/messages';

const Messages: React.FC = () => {
  const [params, setParams] = useState<MessageListParams>({
    page: 1,
    page_size: PAGINATION.defaultPageSize,
    search: '',
    direction: undefined,
  });

  const { data, isLoading, error } = useMessages(params);

  const handleSearch = (value: string) => {
    setParams((prev) => ({ ...prev, search: value, page: 1 }));
  };

  const handleDirectionFilter = (direction: string) => {
    setParams((prev) => ({
      ...prev,
      direction: direction === '' ? undefined : (direction as 'inbound' | 'outbound'),
      page: 1,
    }));
  };

  const goToPage = (page: number) => {
    setParams((prev) => ({ ...prev, page }));
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Messages</h1>
          <p className="text-sm text-gray-500 mt-1">
            {data ? `${formatNumber(data.total)} total messages` : 'Loading...'}
          </p>
        </div>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search messages..."
              value={params.search ?? ''}
              onChange={(e) => handleSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 rounded-lg border border-gray-300 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
            />
          </div>
          <select
            value={params.direction ?? ''}
            onChange={(e) => handleDirectionFilter(e.target.value)}
            className="px-4 py-2 rounded-lg border border-gray-300 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
          >
            <option value="">All Directions</option>
            <option value="inbound">{MESSAGE_DIRECTION.inbound}</option>
            <option value="outbound">{MESSAGE_DIRECTION.outbound}</option>
          </select>
        </div>

        {/* Table */}
        {isLoading ? (
          <div className="flex items-center justify-center h-64">
            <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
          </div>
        ) : error ? (
          <div className="text-center py-16 text-red-600">Failed to load messages.</div>
        ) : data && data.items.length > 0 ? (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Business</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Phone</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Direction</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Content</th>
                    <th className="text-right px-4 py-3 font-medium text-gray-600">Tokens</th>
                    <th className="text-right px-4 py-3 font-medium text-gray-600">Response (ms)</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Time</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {data.items.map((msg) => (
                    <tr key={msg.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 font-medium text-gray-900">{msg.business_name}</td>
                      <td className="px-4 py-3 text-gray-700">{msg.phone}</td>
                      <td className="px-4 py-3">
                        <span
                          className={`inline-block px-2 py-0.5 text-xs font-medium rounded-full ${
                            msg.direction === 'inbound'
                              ? 'bg-blue-100 text-blue-800'
                              : 'bg-green-100 text-green-800'
                          }`}
                        >
                          {MESSAGE_DIRECTION[msg.direction]}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-700 max-w-xs">
                        <div className="flex items-center gap-1.5">
                          <MessageSquare className="w-3.5 h-3.5 text-gray-400 flex-shrink-0" />
                          {truncateText(msg.content, 80)}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-right text-gray-700">{formatNumber(msg.tokens_used)}</td>
                      <td className="px-4 py-3 text-right text-gray-700">{formatNumber(msg.response_time_ms)}</td>
                      <td className="px-4 py-3 text-gray-500 whitespace-nowrap">{formatDateTime(msg.created_at)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            {/* Pagination */}
            {data.total_pages > 1 && (
              <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200 bg-gray-50">
                <span className="text-sm text-gray-600">
                  Page {data.page} of {data.total_pages}
                </span>
                <div className="flex gap-2">
                  <button
                    onClick={() => goToPage(data.page - 1)}
                    disabled={data.page <= 1}
                    className="p-1.5 rounded-lg border border-gray-300 hover:bg-white disabled:opacity-40 disabled:cursor-not-allowed"
                  >
                    <ChevronLeft className="w-4 h-4" />
                  </button>
                  <button
                    onClick={() => goToPage(data.page + 1)}
                    disabled={data.page >= data.total_pages}
                    className="p-1.5 rounded-lg border border-gray-300 hover:bg-white disabled:opacity-40 disabled:cursor-not-allowed"
                  >
                    <ChevronRight className="w-4 h-4" />
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="text-center py-16 text-gray-500">No messages found.</div>
        )}
      </div>
    </Layout>
  );
};

export default Messages;
