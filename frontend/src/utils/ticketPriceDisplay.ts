import { SHOW_TICKET_PRICES_ON_SITE } from '../config/ticketDisplay';

/** Amount shown in UI (0 when fares are hidden on site). */
export function uiTicketPrice(amount: number | null | undefined): number {
  const n = Number(amount) || 0;
  return SHOW_TICKET_PRICES_ON_SITE ? n : 0;
}

export function formatUiTicketPrice(
  amount: number | null | undefined,
  language: string
): string {
  const v = uiTicketPrice(amount);
  if (language === 'en') return v.toLocaleString('en-US');
  if (language === 'ar') return v.toLocaleString('ar-SA');
  return v.toLocaleString('fa-IR');
}