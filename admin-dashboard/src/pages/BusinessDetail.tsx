import React from 'react';
import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Building2, Mail, Phone, MapPin, Loader2 } from 'lucide-react';
import Layout from '../components/Layout';
import { useBusinessDetail } from '../hooks/useApi';
import { formatCurrency, formatDate, formatNumber } from '../utils/formatters';
import { BUSINESS_STATUS } from '../utils/constants';

const BusinessDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const { data: biz, isLoading, error } = useBusinessDetail(id ?? '');

  if (isLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <Loader2 className="w-8 h-8 animate-spin text-indigo-600" />
        </div>
      </Layout>
    );
  }

  if (error || !biz) {
    return (
      <Layout>
        <div className="text-center py-16 text-red-600">Failed to load business details.</div>
      </Layout>
    );
  }

  const statusInfo = BUSINESS_STATUS[biz.status] ?? {
    label: biz.status,
    color: 'bg-gray-100 text-gray-800',
  };

  return (
    <Layout>
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Link
            to="/businesses"
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <ArrowLeft className="w-5 h-5 text-gray-600" />
          </Link>
          <div>
            <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
              <Building2 className="w-6 h-6 text-indigo-600" />
              {biz.name}
            </h1>
            <span className={`inline-block mt-1 px-2 py-0.5 text-xs font-medium rounded-full ${statusInfo.color}`}>
              {statusInfo.label}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Info Card */}
          <div className="lg:col-span-2 bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Business Information</h2>
            <dl className="grid grid-cols-1 sm:grid-cols-2 gap-x-6 gap-y-4 text-sm">
              <div>
                <dt className="text-gray-500">Owner</dt>
                <dd className="font-medium text-gray-900">{biz.owner_name}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Category</dt>
                <dd className="font-medium text-gray-900">{biz.category}</dd>
              </div>
              <div>
                <dt className="text-gray-500 flex items-center gap-1"><Phone className="w-3.5 h-3.5" /> Phone</dt>
                <dd className="font-medium text-gray-900">{biz.phone}</dd>
              </div>
              <div>
                <dt className="text-gray-500 flex items-center gap-1"><Mail className="w-3.5 h-3.5" /> Email</dt>
                <dd className="font-medium text-gray-900">{biz.email}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="text-gray-500 flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> Address</dt>
                <dd className="font-medium text-gray-900">{biz.address}</dd>
              </div>
              {biz.gstin && (
                <div>
                  <dt className="text-gray-500">GSTIN</dt>
                  <dd className="font-medium text-gray-900">{biz.gstin}</dd>
                </div>
              )}
              <div>
                <dt className="text-gray-500">Plan</dt>
                <dd className="font-medium text-gray-900 capitalize">{biz.plan}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Joined</dt>
                <dd className="font-medium text-gray-900">{formatDate(biz.created_at)}</dd>
              </div>
              <div>
                <dt className="text-gray-500">Last Active</dt>
                <dd className="font-medium text-gray-900">{formatDate(biz.last_active)}</dd>
              </div>
            </dl>
          </div>

          {/* Stats Sidebar */}
          <div className="space-y-4">
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="text-sm font-medium text-gray-500 mb-1">Total Messages</h3>
              <p className="text-2xl font-bold text-gray-900">{formatNumber(biz.total_messages)}</p>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="text-sm font-medium text-gray-500 mb-1">Total Revenue</h3>
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(biz.total_revenue)}</p>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="text-sm font-medium text-gray-500 mb-1">Monthly Revenue</h3>
              <p className="text-2xl font-bold text-gray-900">{formatCurrency(biz.monthly_revenue)}</p>
            </div>
            <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
              <h3 className="text-sm font-medium text-gray-500 mb-1">Subscription</h3>
              <p className="text-sm text-gray-700">
                {formatDate(biz.subscription_start)} &mdash; {formatDate(biz.subscription_end)}
              </p>
            </div>
          </div>
        </div>

        {/* Notes */}
        {biz.notes && (
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
            <h2 className="text-lg font-semibold text-gray-900 mb-2">Notes</h2>
            <p className="text-sm text-gray-700 whitespace-pre-wrap">{biz.notes}</p>
          </div>
        )}
      </div>
    </Layout>
  );
};

export default BusinessDetail;
