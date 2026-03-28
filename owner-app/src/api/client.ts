import axios from 'axios';
import { API_BASE_URL } from '../utils/constants';

const TOKEN_KEY = 'owner_token';

/**
 * Pre-configured Axios instance with JWT auth and 401 handling.
 */
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Attach JWT token to every request
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token && config.headers) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// On 401, clear auth and redirect to login
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem('owner_business');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
