/** API base URL - empty string to use Vite proxy */
export const API_BASE_URL = '';

/** localStorage key for the admin JWT token */
export const TOKEN_KEY = 'admin_token';

/** localStorage key for admin user info */
export const USER_KEY = 'admin_user';

/** Chart color palette */
export const CHART_COLORS = {
  primary: '#6366f1',
  secondary: '#8b5cf6',
  success: '#22c55e',
  warning: '#f59e0b',
  danger: '#ef4444',
  info: '#3b82f6',
  muted: '#94a3b8',
} as const;

/** Chart color array for series */
export const CHART_SERIES_COLORS = [
  '#6366f1',
  '#8b5cf6',
  '#ec4899',
  '#f59e0b',
  '#22c55e',
  '#3b82f6',
  '#14b8a6',
  '#f97316',
] as const;

/** Stale time values for React Query (in ms) */
export const STALE_TIMES = {
  dashboard: 30_000,
  lists: 60_000,
  detail: 60_000,
  metrics: 30_000,
  health: 15_000,
} as const;

/** Pagination defaults */
export const PAGINATION = {
  defaultPageSize: 20,
  pageSizeOptions: [10, 20, 50, 100],
} as const;

/** Business status labels and colors */
export const BUSINESS_STATUS: Record<string, { label: string; color: string }> = {
  active: { label: 'Active', color: 'bg-green-100 text-green-800' },
  inactive: { label: 'Inactive', color: 'bg-gray-100 text-gray-800' },
  suspended: { label: 'Suspended', color: 'bg-red-100 text-red-800' },
  trial: { label: 'Trial', color: 'bg-yellow-100 text-yellow-800' },
} as const;

/** Message direction labels */
export const MESSAGE_DIRECTION = {
  inbound: 'Inbound',
  outbound: 'Outbound',
} as const;
