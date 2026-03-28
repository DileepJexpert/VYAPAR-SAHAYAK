import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Building2, Search, ChevronLeft, ChevronRight, Loader2 } from 'lucide-react';
import Layout from '../components/Layout';
import { useBusinesses } from '../hooks/useApi';
import { formatDate, formatCurrency, formatNumber } from '../utils/formatters';
import { BUSINESS_STATUS, PAGINATION } from '../utils/constants';
import type { BusinessListParams } from '../api/businesses';

const Businesses: React.FC = () => {
  const [params, setParams] = useState<BusinessListParams>({
    page: 1,
    page_size: PAGINATION.defaultPageSize,
    search: '',
    status: '',
    sort_by: 'created_at',
    sort_order: 'desc',
  });

  const { data, isLoading, error } = useBusinesses(params);

  const handleSearch = (value: string) => {
    setParams((prev) => ({ ...prev, search: value, page: 1 }));
  };

  const handleStatusFilter = (status: string) => {
    setParams((prev) => ({ ...prev, status, page: 1 }));
  };

  const goToPage = (page: number) => {
    setParams((prev) => ({ ...prev, page }));
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Businesses</h1>
            <p className="text-sm text-gray-500 mt-1">
              {data ? `${formatNumber(data.total)} businesses registered` : 'Loading...'}
            </p>
          </div>
        </div>

        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              placeholder="Search businesses..."
              value={params.search ?? ''}
              onChange={(e) => handleSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 rounded-lg border border-gray-300 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
            />
          </div>
          <select
            value={params.status ?? ''}
            onChange={(e) => handleStatusFilter(e.target.value)}
            className="px-4 py-2 rounded-lg border border-gray-300 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 outline-none"
          >
            <option value="">All Statuses</option>
            {Object.entries(BUSINESS_STATUS).map(([key, { label }]) => (
              <option key={key} value={key}>{label}</option>
            ))}
          </select>
        </div>

        {/* Table */}
        {isLoading ? (
          <div className="flex items-center justify-center h-64">
            <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
          </div>
        ) : error ? (
          <div className="text-center py-16 text-red-600">Failed to load businesses.</div>
        ) : data && data.items.length > 0 ? (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50 border-b border-gray-200">
                  <tr>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Business</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Owner</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Status</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Plan</th>
                    <th className="text-right px-4 py-3 font-medium text-gray-600">Messages</th>
                    <th className="text-right px-4 py-3 font-medium text-gray-600">Revenue</th>
                    <th className="text-left px-4 py-3 font-medium text-gray-600">Joined</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-100">
                  {data.items.map((biz) => {
                    const statusInfo = BUSINESS_STATUS[biz.status] ?? {
                      label: biz.status,
                      color: 'bg-gray-100 text-gray-800',
                    };
                    return (
                      <tr key={biz.id} className="hover:bg-gray-50 transition-colors">
                        <td className="px-4 py-3">
                          <Link
                            to={`/businesses/${biz.id}`}
                            className="flex items-center gap-2 text-indigo-600 hover:text-indigo-800 font-medium"
                          >
                            <Building2 className="w-4 h-4" />
                            {biz.name}
                          </Link>
                        </td>
                        <td className="px-4 py-3 text-gray-700">{biz.owner_name}</td>
                        <td className="px-4 py-3">
                          <span className={`inline-block px-2 py-0.5 text-xs font-medium rounded-full ${statusInfo.color}`}>
                            {statusInfo.label}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-gray-700 capitalize">{biz.plan}</td>
                        <td className="px-4 py-3 text-right text-gray-700">{formatNumber(biz.message_count)}</td>
                        <td className="px-4 py-3 text-right text-gray-700">{formatCurrency(biz.monthly_revenue)}</td>
                        <td className="px-4 py-3 text-gray-500">{formatDate(biz.created_at)}</td>
                      </tr>
                    );
                  })}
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
          <div className="text-center py-16 text-gray-500">No businesses found.</div>
        )}
      </div>
    </Layout>
  );
};

export default Businesses;
