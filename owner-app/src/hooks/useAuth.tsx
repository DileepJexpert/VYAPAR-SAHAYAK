import React, {
  createContext,
  useContext,
  useState,
  useCallback,
  useEffect,
} from 'react';
import {
  requestOTP as apiRequestOTP,
  verifyOTP as apiVerifyOTP,
  type OTPVerifyResponse,
} from '../api/auth';

const TOKEN_KEY = 'owner_token';
const BUSINESS_KEY = 'owner_business';

export interface Business {
  id: string;
  name: string;
  phone: string;
  category?: string;
  address?: string;
}

interface AuthContextValue {
  /** Current business info, null when not authenticated */
  business: Business | null;
  /** Whether a valid token and business exist in storage */
  isAuthenticated: boolean;
  /** Request an OTP for the given phone number */
  requestOTP: (phone: string) => Promise<{ message: string; expiresIn: number }>;
  /** Verify OTP and persist session */
  verifyOTP: (phone: string, otp: string) => Promise<OTPVerifyResponse>;
  /** Clear session and redirect to login */
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

function loadBusiness(): Business | null {
  try {
    const raw = localStorage.getItem(BUSINESS_KEY);
    return raw ? (JSON.parse(raw) as Business) : null;
  } catch {
    return null;
  }
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [business, setBusiness] = useState<Business | null>(loadBusiness);
  const [isAuthenticated, setIsAuthenticated] = useState(
    () => !!localStorage.getItem(TOKEN_KEY) && !!loadBusiness()
  );

  // Sync across tabs
  useEffect(() => {
    const handler = (e: StorageEvent) => {
      if (e.key === TOKEN_KEY || e.key === BUSINESS_KEY) {
        const token = localStorage.getItem(TOKEN_KEY);
        const biz = loadBusiness();
        setBusiness(biz);
        setIsAuthenticated(!!token && !!biz);
      }
    };
    window.addEventListener('storage', handler);
    return () => window.removeEventListener('storage', handler);
  }, []);

  const requestOTP = useCallback(async (phone: string) => {
    return apiRequestOTP(phone);
  }, []);

  const verifyOTP = useCallback(async (phone: string, otp: string) => {
    const result = await apiVerifyOTP(phone, otp);
    localStorage.setItem(TOKEN_KEY, result.token);
    localStorage.setItem(BUSINESS_KEY, JSON.stringify(result.business));
    setBusiness(result.business);
    setIsAuthenticated(true);
    return result;
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(BUSINESS_KEY);
    setBusiness(null);
    setIsAuthenticated(false);
    window.location.href = '/login';
  }, []);

  return (
    <AuthContext.Provider
      value={{ business, isAuthenticated, requestOTP, verifyOTP, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

/**
 * Access auth state and actions. Must be used within an AuthProvider.
 */
export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
