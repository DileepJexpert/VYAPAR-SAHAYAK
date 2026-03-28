import { format, formatDistanceToNow, parseISO } from 'date-fns';

/**
 * Format a number as Indian Rupees in lakhs format (e.g., ₹1,23,456.00)
 */
export function formatCurrency(amount: number): string {
  const formatter = new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  });
  return formatter.format(amount);
}

/**
 * Format a large currency value in lakhs (e.g., ₹12.5L)
 */
export function formatCurrencyLakhs(amount: number): string {
  if (amount >= 10_000_000) {
    return `₹${(amount / 10_000_000).toFixed(2)}Cr`;
  }
  if (amount >= 100_000) {
    return `₹${(amount / 100_000).toFixed(2)}L`;
  }
  return formatCurrency(amount);
}

/**
 * Format a date string to a readable format
 */
export function formatDate(dateString: string, pattern: string = 'dd MMM yyyy'): string {
  const date = parseISO(dateString);
  return format(date, pattern);
}

/**
 * Format a date string to a readable date-time format
 */
export function formatDateTime(dateString: string): string {
  const date = parseISO(dateString);
  return format(date, 'dd MMM yyyy, hh:mm a');
}

/**
 * Format a date as relative time (e.g., "2 hours ago")
 */
export function formatRelativeTime(dateString: string): string {
  const date = parseISO(dateString);
  return formatDistanceToNow(date, { addSuffix: true });
}

/**
 * Format a number with Indian number system grouping (e.g., 1,23,456)
 */
export function formatNumber(value: number): string {
  return new Intl.NumberFormat('en-IN').format(value);
}

/**
 * Format a percentage value
 */
export function formatPercentage(value: number, decimals: number = 1): string {
  return `${value.toFixed(decimals)}%`;
}

/**
 * Truncate text to a given length with ellipsis
 */
export function truncateText(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return `${text.slice(0, maxLength)}…`;
}
