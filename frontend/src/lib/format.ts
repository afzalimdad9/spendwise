
/**
 * Formatting helpers shared by dashboard components.
 * Keeping formatting centralized avoids inconsistent money/date displays.
 */
export function formatCurrency(value: string | number, currency = "PKR"): string {
  return new Intl.NumberFormat("en-PK", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(Number(value));
}

export function formatMonth(value: string): string {
  const date = new Date(`${value}-01T00:00:00`);
  return new Intl.DateTimeFormat("en", {
    month: "short",
    year: "numeric",
  }).format(date);
}
