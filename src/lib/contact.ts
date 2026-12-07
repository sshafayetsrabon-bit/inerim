// Contact helpers and the verified Google Business Profile links. Phone numbers live in the CMS
// (Settings.phone may hold several, comma-separated), so everything here derives from that one field.
import type { Settings } from './types';

/** Google Maps place for the verified INERIM Interior listing (CID taken from the Business Profile). */
export const GBP_MAPS_URL = 'https://www.google.com/maps?cid=5726496141375127427';
/** Short link customers use to leave a Google review. */
export const GBP_REVIEW_URL = 'https://g.page/r/CYM_T3rmmXhPEAE/review';

/** Every phone number in Settings.phone, trimmed. */
export const phoneList = (s: Pick<Settings, 'phone'>) =>
  s.phone
    .split(/[,;\n]/)
    .map((p) => p.trim())
    .filter(Boolean);

/** Bangladesh number in international digits ("+88 0163 242 0060" → "8801632420060"). */
export const intlDigits = (raw: string) => {
  const d = raw.replace(/\D/g, '');
  if (d.startsWith('8800')) return `880${d.slice(4)}`;
  if (d.startsWith('880')) return d;
  if (d.startsWith('0')) return `88${d}`;
  return d;
};

export const telHref = (raw: string) => `tel:+${intlDigits(raw)}`;
/** tel: link for the first (primary) number. */
export const primaryTel = (s: Pick<Settings, 'phone' | 'whatsapp'>) => telHref(phoneList(s)[0] ?? s.whatsapp);
/** Primary number formatted for E.164 structured data. */
export const e164 = (raw: string) => `+${intlDigits(raw)}`;

/** Embeddable map for the contact page (no API key needed). */
export const mapEmbedSrc = (address: string) => `https://maps.google.com/maps?q=${encodeURIComponent(`INERIM Interior ${address}`)}&hl=en&z=16&output=embed`;
