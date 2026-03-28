import apiClient from './client';

export interface OTPRequestResponse {
  message: string;
  expiresIn: number;
}

export interface OTPVerifyResponse {
  token: string;
  business: {
    id: string;
    name: string;
    phone: string;
    category?: string;
    address?: string;
  };
}

/**
 * Request OTP for phone-based login.
 */
export async function requestOTP(phone: string): Promise<OTPRequestResponse> {
  const { data } = await apiClient.post<OTPRequestResponse>(
    '/api/v1/owner/auth/request-otp',
    { phone }
  );
  return data;
}

/**
 * Verify OTP and receive JWT + business info.
 */
export async function verifyOTP(
  phone: string,
  otp: string
): Promise<OTPVerifyResponse> {
  const { data } = await apiClient.post<OTPVerifyResponse>(
    '/api/v1/owner/auth/verify-otp',
    { phone, otp }
  );
  return data;
}
