/**
 * Indian currency and date formatting utilities.
 */

/**
 * Format paisa amount to Indian Rupee string with lakhs grouping.
 * e.g. 12345600 paisa -> "₹1,23,456"
 */
export function formatAmount(paisa: number): string {
  const rupees = Math.round(paisa) / 100;
  const isNegative = rupees < 0;
  const abs = Math.abs(rupees);

  const [intPart, decPart] = abs.toFixed(2).split('.');

  // Indian grouping: last 3 digits, then groups of 2
  let formatted: string;
  if (intPart.length <= 3) {
    formatted = intPart;
  } else {
    const last3 = intPart.slice(-3);
    const remaining = intPart.slice(0, -3);
    const grouped = remaining.replace(/\B(?=(\d{2})+(?!\d))/g, ',');
    formatted = `${grouped},${last3}`;
  }

  // Drop .00 for whole rupees
  const result = decPart === '00' ? formatted : `${formatted}.${decPart}`;
  return `${isNegative ? '-' : ''}₹${result}`;
}

const MONTHS_SHORT = [
  'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
  'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
];

/**
 * Format ISO date string to "DD MMM YYYY".
 * e.g. "2025-03-15T10:00:00Z" -> "15 Mar 2025"
 */
export function formatDate(date: string): string {
  const d = new Date(date);
  const day = String(d.getDate()).padStart(2, '0');
  const month = MONTHS_SHORT[d.getMonth()];
  const year = d.getFullYear();
  return `${day} ${month} ${year}`;
}

/**
 * Format ISO date string to relative Hindi-style label.
 * "Aaj" for today, "Kal" for yesterday/tomorrow, otherwise DD MMM YYYY.
 */
export function formatRelativeDate(date: string): string {
  const d = new Date(date);
  const now = new Date();

  const target = new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate()).getTime();

  const diffDays = Math.round((target - today) / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return 'Aaj';
  if (diffDays === -1) return 'Kal';
  if (diffDays === 1) return 'Kal';
  if (diffDays === -2) return 'Parson';

  return formatDate(date);
}
