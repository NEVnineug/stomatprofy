import servicesJson from '../data/services.json';
import doctorsJson from '../data/doctors.json';
import assistantsJson from '../data/assistants.json';
import casesJson from '../data/cases.json';
import galleryJson from '../data/gallery.json';
import heroJson from '../data/hero.json';
import imagesJson from '../data/images.json';

export type PriceChild = { code: string; name: string; price: string };
export type PriceItem = { code: string; name: string; price: string; main: boolean; children?: PriceChild[] };
export type PriceGroup = { title: string; items: PriceItem[] };
export type Section =
  | { title: string; kind: 'text'; paragraphs: string[] }
  | { title: string; kind: 'cards' | 'steps'; items: { title: string; text: string }[] };

export type Service = {
  slug: string;
  name: string;
  short: string;
  icon: string;
  h1: string;
  lead: string;
  card: string;
  seoTitle: string;
  seoDescription: string;
  priceFrom: { label: string; value: string };
  facts: { value: string; label: string }[];
  symptoms: string[];
  sections: Section[];
  quote: string;
  image: string;
  doctors: string[];
  cases: string[];
  gallery: string;
  prices: PriceGroup[];
};

export type Doctor = {
  slug: string;
  name: string;
  short: string;
  role: string;
  title: string;
  since: number;
  badges: string[];
  shift: number;
  timeline: { when: string; text: string }[];
  quote: string;
  photo: string;
  certificates: string[];
  services: string[];
  cases: string[];
};

export type Assistant = { name: string; education: string; since: number | null; photo: string };
export type Case = {
  id: string;
  title: string;
  patient: string;
  problem: string;
  treatment: string[];
  result: string;
  duration: string;
  services: string[];
  doctors: string[];
  pairs: { before: string; after: string }[];
};
export type GalleryCat = { id: string; title: string; images: string[] };
export type ImageMeta = { w: number; h: number; widths: number[] };

export const services = servicesJson as Service[];
export const doctors = doctorsJson as Doctor[];
export const assistants = assistantsJson as Assistant[];
export const cases = casesJson as Case[];
export const gallery = galleryJson as GalleryCat[];
export const hero = heroJson as string[];
export const images = imagesJson as Record<string, ImageMeta>;

export const serviceBySlug = (slug: string) => services.find((s) => s.slug === slug)!;
export const doctorBySlug = (slug: string) => doctors.find((d) => d.slug === slug)!;
export const caseById = (id: string) => cases.find((c) => c.id === id)!;

export const serviceUrl = (slug: string) => `/napriamky/${slug}/`;
export const doctorUrl = (slug: string) => `/spetsialisty/${slug}/`;

/** Picks the URL of the largest variant not wider than `max`. */
export function imgUrl(base: string, max = 99999) {
  const m = images[base];
  if (!m) return `${base}.webp`;
  const ok = m.widths.filter((w) => w <= max);
  const w = ok.length ? ok[ok.length - 1] : m.widths[0];
  return `${base}-${w}.webp`;
}

/** "від 2200" -> "від 2 200"; "1000" -> "1 000" */
export function formatPrice(p: string) {
  // Thousands separated by a no-break space so "17 000" never wraps.
  return p
    .replace(/\d{4,}/g, (n) => Number(n).toLocaleString('uk-UA').replace(/[\s\u00a0\u202f]/g, '\u00a0'))
    .replace(/^від\s+/, 'від\u00a0');
}

export const docName = (d: Doctor) => {
  const [last, first, middle] = d.name.split(' ');
  return { last, first, middle: middle ?? '' };
};

/** All price rows flattened with their service, for the prices page / search. */
export function allPriceRows() {
  return services.map((s) => ({ service: s, groups: s.prices }));
}

export function plural(n: number, one: string, few: string, many: string) {
  const m10 = n % 10;
  const m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
  return many;
}
