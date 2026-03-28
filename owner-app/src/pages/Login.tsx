import { useState, type FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { Phone, Shield } from 'lucide-react';
import { useAuth } from '../hooks/useAuth';

export default function Login() {
  const { requestOTP, verifyOTP } = useAuth();
  const navigate = useNavigate();

  const [phone, setPhone] = useState('');
  const [otp, setOtp] = useState('');
  const [otpSent, setOtpSent] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const validPhone = /^\d{10}$/.test(phone);
  const validOtp = /^\d{6}$/.test(otp);

  async function handleSendOTP(e: FormEvent) {
    e.preventDefault();
    if (!validPhone) return;
    setLoading(true);
    setError('');
    try {
      await requestOTP(`+91${phone}`);
      setOtpSent(true);
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Phone not found or OTP failed');
    } finally {
      setLoading(false);
    }
  }

  async function handleVerify(e: FormEvent) {
    e.preventDefault();
    if (!validOtp) return;
    setLoading(true);
    setError('');
    try {
      await verifyOTP(`+91${phone}`, otp);
      navigate('/dashboard', { replace: true });
    } catch (err: any) {
      setError(err?.response?.data?.message || 'Wrong OTP. Try again.');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm space-y-6">
        <div className="text-center">
          <div className="mx-auto w-16 h-16 rounded-full bg-emerald-100 flex items-center justify-center mb-4">
            <Shield size={32} className="text-emerald-600" />
          </div>
          <h1 className="text-2xl font-bold text-gray-900">Vyapar Sahayak</h1>
          <p className="text-gray-500 mt-1">Apne business ka hisaab rakhein</p>
        </div>

        {error && (
          <div className="bg-red-50 text-red-700 text-sm rounded-lg p-3 text-center">{error}</div>
        )}

        {!otpSent ? (
          <form onSubmit={handleSendOTP} className="space-y-4">
            <label className="block text-sm font-medium text-gray-700">Phone Number</label>
            <div className="flex items-center gap-2">
              <span className="h-14 flex items-center px-3 bg-gray-100 rounded-lg text-gray-600 font-medium">+91</span>
              <input
                type="tel"
                inputMode="numeric"
                maxLength={10}
                value={phone}
                onChange={(e) => setPhone(e.target.value.replace(/\D/g, ''))}
                placeholder="9876543210"
                className="flex-1 h-14 rounded-lg bg-gray-100 px-4 text-lg focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
            <button
              type="submit"
              disabled={!validPhone || loading}
              className="w-full h-14 rounded-lg bg-emerald-600 text-white text-lg font-semibold disabled:opacity-50"
            >
              {loading ? 'Sending...' : 'Send OTP'}
            </button>
          </form>
        ) : (
          <form onSubmit={handleVerify} className="space-y-4">
            <div className="flex items-center gap-2 text-sm text-gray-500">
              <Phone size={16} />
              <span>OTP sent to +91 {phone}</span>
              <button type="button" onClick={() => { setOtpSent(false); setOtp(''); }} className="ml-auto text-emerald-600 font-medium">Change</button>
            </div>
            <label className="block text-sm font-medium text-gray-700">Enter OTP</label>
            <input
              type="tel"
              inputMode="numeric"
              maxLength={6}
              value={otp}
              onChange={(e) => setOtp(e.target.value.replace(/\D/g, ''))}
              placeholder="6-digit OTP"
              autoFocus
              className="w-full h-14 rounded-lg bg-gray-100 px-4 text-center text-2xl tracking-[0.5em] focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
            <button
              type="submit"
              disabled={!validOtp || loading}
              className="w-full h-14 rounded-lg bg-emerald-600 text-white text-lg font-semibold disabled:opacity-50"
            >
              {loading ? 'Verifying...' : 'Verify & Login'}
            </button>
          </form>
        )}
      </div>
    </div>
  );
}
