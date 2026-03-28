/**
 * App-wide constants.
 */

/** Base URL for API requests. Empty string means same-origin / proxy. */
export const API_BASE_URL = '';

/** Transaction type display configuration. */
export const TRANSACTION_TYPES = {
  sale: {
    label: 'Sale',
    labelHi: 'Bikri',
    emoji: '💰',
    color: 'text-emerald-600',
    bgColor: 'bg-emerald-50',
    borderColor: 'border-emerald-200',
    badgeColor: 'bg-emerald-100 text-emerald-800',
  },
  purchase: {
    label: 'Purchase',
    labelHi: 'Kharidari',
    emoji: '🛒',
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    borderColor: 'border-blue-200',
    badgeColor: 'bg-blue-100 text-blue-800',
  },
  payment_in: {
    label: 'Payment In',
    labelHi: 'Payment Aaya',
    emoji: '📥',
    color: 'text-green-600',
    bgColor: 'bg-green-50',
    borderColor: 'border-green-200',
    badgeColor: 'bg-green-100 text-green-800',
  },
  payment_out: {
    label: 'Payment Out',
    labelHi: 'Payment Gaya',
    emoji: '📤',
    color: 'text-red-600',
    bgColor: 'bg-red-50',
    borderColor: 'border-red-200',
    badgeColor: 'bg-red-100 text-red-800',
  },
  expense: {
    label: 'Expense',
    labelHi: 'Kharcha',
    emoji: '💸',
    color: 'text-orange-600',
    bgColor: 'bg-orange-50',
    borderColor: 'border-orange-200',
    badgeColor: 'bg-orange-100 text-orange-800',
  },
  credit: {
    label: 'Credit',
    labelHi: 'Udhari',
    emoji: '📝',
    color: 'text-amber-600',
    bgColor: 'bg-amber-50',
    borderColor: 'border-amber-200',
    badgeColor: 'bg-amber-100 text-amber-800',
  },
} as const;

export type TransactionType = keyof typeof TRANSACTION_TYPES;

/** Payment mode labels */
export const PAYMENT_MODES = {
  cash: { label: 'Cash', emoji: '💵' },
  upi: { label: 'UPI', emoji: '📱' },
  bank_transfer: { label: 'Bank Transfer', emoji: '🏦' },
  cheque: { label: 'Cheque', emoji: '📄' },
  card: { label: 'Card', emoji: '💳' },
  other: { label: 'Other', emoji: '🔄' },
} as const;

/** Items per page for paginated lists */
export const PAGE_SIZE = 20;
