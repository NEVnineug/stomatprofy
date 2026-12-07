import type { APIRoute } from 'astro';
import { services, doctors } from '../lib/data';

const pages = [
  ['/', '1.0'],
  ['/napriamky/', '0.9'],
  ['/spetsialisty/', '0.9'],
  ['/finansy/tsiny/', '0.9'],
  ['/cases/', '0.8'],
  ['/kontakty/', '0.8'],
  ['/pro-kliniku/', '0.7'],
  ['/finansy/prohnoz/', '0.5'],
  ['/photogallery/', '0.5'],
  ...services.map((s) => [`/napriamky/${s.slug}/`, '0.9']),
  ...doctors.map((d) => [`/spetsialisty/${d.slug}/`, '0.6']),
];

export const GET: APIRoute = ({ site }) => {
  const base = (site?.href ?? 'https://stomatprofy.com.ua/').replace(/\/$/, '');
  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${pages.map(([p, pr]) => `  <url><loc>${base}${p}</loc><priority>${pr}</priority></url>`).join('\n')}
</urlset>`;
  return new Response(body, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
