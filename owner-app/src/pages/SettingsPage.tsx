import { useState, useEffect } from 'react';
import { useSettings, useUpdateSettings } from '../hooks/useApi';
import { useAuth } from '../hooks/useAuth';
import TopBar from '../components/TopBar';
import { Save, LogOut, Download } from 'lucide-react';

export default function SettingsPage() {
  const { data: settings, isLoading } = useSettings();
  const updateSettings = useUpdateSettings();
  const { logout } = useAuth();

  const [form, setForm] = useState({
    business_name: '',
    owner_name: '',
    gstin: '',
    address: '',
    language: 'hinglish',
    daily_summary_time: '21:00',
    daily_summary_enabled: true,
    auto_reply_enabled: true,
    auto_reply_message: '',
  });

  useEffect(() => {
    if (settings) {
      setForm({
        business_name: settings.business_name || '',
        owner_name: settings.owner_name || '',
        gstin: settings.gstin || '',
        address: settings.address || '',
        language: settings.language || 'hinglish',
        daily_summary_time: settings.daily_summary_time || '21:00',
        daily_summary_enabled: settings.daily_summary_enabled ?? true,
        auto_reply_enabled: settings.auto_reply_enabled ?? true,
        auto_reply_message: settings.auto_reply_message || '',
      });
    }
  }, [settings]);

  const handleSave = () => {
    updateSettings.mutate(form);
  };

  if (isLoading) {
    return (
      <div>
        <TopBar title="Settings" />
        <div className="p-4 space-y-3">
          {[1, 2, 3, 4].map((i) => <div key={i} className="h-14 bg-gray-100 rounded-xl animate-pulse" />)}
        </div>
      </div>
    );
  }

  const Field = ({ label, value, onChange, type = 'text' }: any) => (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <input
        type={type}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="w-full h-12 px-4 rounded-xl border border-gray-300 focus:ring-2 focus:ring-primary-500 focus:outline-none"
      />
    </div>
  );

  return (
    <div>
      <TopBar title="Settings" />
      <div className="p-4 space-y-4 pb-24">
        <Field label="Business Name" value={form.business_name} onChange={(v: string) => setForm({ ...form, business_name: v })} />
        <Field label="Owner Name" value={form.owner_name} onChange={(v: string) => setForm({ ...form, owner_name: v })} />
        <Field label="GSTIN" value={form.gstin} onChange={(v: string) => setForm({ ...form, gstin: v })} />
        <Field label="Address" value={form.address} onChange={(v: string) => setForm({ ...form, address: v })} />

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Language</label>
          <select
            value={form.language}
            onChange={(e) => setForm({ ...form, language: e.target.value })}
            className="w-full h-12 px-4 rounded-xl border border-gray-300"
          >
            <option value="hindi">Hindi</option>
            <option value="english">English</option>
            <option value="hinglish">Hinglish</option>
          </select>
        </div>

        <Field label="Daily Summary Time" value={form.daily_summary_time} onChange={(v: string) => setForm({ ...form, daily_summary_time: v })} type="time" />

        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">Daily Summary</span>
          <button
            onClick={() => setForm({ ...form, daily_summary_enabled: !form.daily_summary_enabled })}
            className={`w-12 h-6 rounded-full transition-colors ${form.daily_summary_enabled ? 'bg-primary-600' : 'bg-gray-300'}`}
          >
            <div className={`w-5 h-5 bg-white rounded-full shadow transform transition-transform ${form.daily_summary_enabled ? 'translate-x-6' : 'translate-x-0.5'}`} />
          </button>
        </div>

        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-700">Auto Reply</span>
          <button
            onClick={() => setForm({ ...form, auto_reply_enabled: !form.auto_reply_enabled })}
            className={`w-12 h-6 rounded-full transition-colors ${form.auto_reply_enabled ? 'bg-primary-600' : 'bg-gray-300'}`}
          >
            <div className={`w-5 h-5 bg-white rounded-full shadow transform transition-transform ${form.auto_reply_enabled ? 'translate-x-6' : 'translate-x-0.5'}`} />
          </button>
        </div>

        {form.auto_reply_enabled && (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Auto Reply Message</label>
            <textarea
              value={form.auto_reply_message}
              onChange={(e) => setForm({ ...form, auto_reply_message: e.target.value })}
              rows={3}
              className="w-full px-4 py-3 rounded-xl border border-gray-300 focus:ring-2 focus:ring-primary-500 focus:outline-none"
            />
          </div>
        )}

        <div className="text-sm text-gray-500">
          Plan: <span className="font-semibold capitalize">{settings?.subscription_plan}</span>
        </div>

        <button
          onClick={handleSave}
          disabled={updateSettings.isPending}
          className="w-full h-12 bg-primary-600 text-white rounded-xl font-semibold flex items-center justify-center gap-2 disabled:opacity-50"
        >
          <Save size={18} /> {updateSettings.isPending ? 'Saving...' : 'Save Settings'}
        </button>

        <a href="/api/v1/owner/export?format=csv" className="w-full h-12 bg-gray-100 text-gray-700 rounded-xl font-medium flex items-center justify-center gap-2">
          <Download size={18} /> Export All Data
        </a>

        <button
          onClick={logout}
          className="w-full h-12 bg-red-50 text-red-600 rounded-xl font-semibold flex items-center justify-center gap-2"
        >
          <LogOut size={18} /> Logout
        </button>
      </div>
    </div>
  );
}
