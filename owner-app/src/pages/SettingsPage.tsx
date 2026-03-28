import { useState, useEffect } from 'react';
import { LogOut, Download, Save } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';
import { useSettings } from '../hooks/useApi';
import apiClient from '../api/client';
import TopBar from '../components/TopBar';

export default function SettingsPage() {
  const { logout } = useAuth();
  const { data: settings, isLoading } = useSettings();

  const [businessName, setBusinessName] = useState('');
  const [ownerName, setOwnerName] = useState('');
  const [gstin, setGstin] = useState('');
  const [address, setAddress] = useState('');
  const [language, setLanguage] = useState('hi');
  const [summaryTime, setSummaryTime] = useState('20:00');
  const [autoReply, setAutoReply] = useState(true);
  const [autoReplyMsg, setAutoReplyMsg] = useState('Dhanyavaad! Aapka message mil gaya hai.');
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (settings) {
      setBusinessName(settings.businessName || '');
      setOwnerName(settings.phone || '');
      setGstin(settings.gstNumber || '');
      setAddress(settings.address || '');
    }
  }, [settings]);

  async function handleSave() {
    setSaving(true);
    try {
      await apiClient.put('/api/v1/owner/settings', {
        businessName, ownerName, gstNumber: gstin, address,
        language, summaryTime, autoReply, autoReplyMessage: autoReplyMsg,
      });
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch {
      /* handle error */
    } finally {
      setSaving(false);
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 pb-16">
        <TopBar title="Settings" />
        <div className="flex items-center justify-center h-64 text-gray-400">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 pb-16">
      <TopBar title="Settings" />
      <main className="px-4 py-4 space-y-4 max-w-2xl mx-auto">
        <div className="bg-white rounded-xl p-4 shadow-sm space-y-4">
          <Field label="Business Name" value={businessName} onChange={setBusinessName} />
          <Field label="Owner Name" value={ownerName} onChange={setOwnerName} />
          <Field label="GSTIN" value={gstin} onChange={setGstin} placeholder="22AAAAA0000A1Z5" />
          <Field label="Address" value={address} onChange={setAddress} />

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Language</label>
            <select value={language} onChange={(e) => setLanguage(e.target.value)}
              className="w-full h-12 rounded-lg border px-3 text-sm bg-white">
              <option value="hi">Hindi</option>
              <option value="en">English</option>
              <option value="hinglish">Hinglish</option>
            </select>
          </div>

          <Field label="Daily Summary Time" value={summaryTime} onChange={setSummaryTime} type="time" />

          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-gray-700">Auto-reply on WhatsApp</span>
            <button onClick={() => setAutoReply(!autoReply)}
              className={`w-12 h-7 rounded-full relative transition-colors ${autoReply ? 'bg-primary-600' : 'bg-gray-300'}`}>
              <span className={`absolute top-0.5 w-6 h-6 bg-white rounded-full shadow transition-transform ${
                autoReply ? 'left-[22px]' : 'left-0.5'
              }`} />
            </button>
          </div>

          {autoReply && (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Auto-reply Message</label>
              <textarea value={autoReplyMsg} onChange={(e) => setAutoReplyMsg(e.target.value)}
                className="w-full rounded-lg border px-3 py-2 text-sm" rows={2} />
            </div>
          )}
        </div>

        <button onClick={handleSave} disabled={saving}
          className="w-full h-12 rounded-lg bg-primary-600 text-white font-semibold flex items-center justify-center gap-2 disabled:opacity-50">
          <Save size={18} /> {saved ? 'Saved!' : saving ? 'Saving...' : 'Save Settings'}
        </button>

        <a href="/api/v1/owner/export?format=csv" download
          className="w-full h-12 rounded-lg bg-gray-100 text-gray-700 font-medium flex items-center justify-center gap-2">
          <Download size={18} /> Export Data
        </a>

        <button onClick={logout}
          className="w-full h-12 rounded-lg bg-red-50 text-red-600 font-semibold flex items-center justify-center gap-2">
          <LogOut size={18} /> Logout
        </button>
      </main>
    </div>
  );
}

function Field({ label, value, onChange, placeholder, type = 'text' }: {
  label: string; value: string; onChange: (v: string) => void; placeholder?: string; type?: string;
}) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      <input type={type} value={value} onChange={(e) => onChange(e.target.value)}
        placeholder={placeholder} className="w-full h-12 rounded-lg border px-3 text-sm" />
    </div>
  );
}
