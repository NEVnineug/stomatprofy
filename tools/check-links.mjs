// Verify that every internal link and asset in a built site points to an existing file.
//
//   node tools/check-links.mjs dist [/base/]
//
// Exits with code 1 and lists the broken URLs if anything is missing.
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { join, extname } from 'node:path';

const [dir = 'dist', rawBase = '/'] = process.argv.slice(2);
const base = ('/' + rawBase.replace(/^\/+|\/+$/g, '') + '/').replace(/^\/\/$/, '/');

const walk = (d) =>
  readdirSync(d).flatMap((n) => {
    const p = join(d, n);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });

const exists = (url) => {
  let p = decodeURIComponent(url.split(/[?#]/)[0]);
  if (!p.startsWith(base)) return false;
  p = join(dir, p.slice(base.length));
  if (p.endsWith('/') || existsSync(join(p, 'index.html'))) return existsSync(join(p, 'index.html'));
  return existsSync(p) && statSync(p).isFile();
};

const broken = new Map();
let checked = 0;
for (const f of walk(dir)) {
  const ext = extname(f);
  if (ext !== '.html' && ext !== '.css') continue;
  const s = readFileSync(f, 'utf8');
  const urls = [];
  if (ext === '.css') for (const m of s.matchAll(/url\(['"]?(\/[^)'"]*)/g)) urls.push(m[1]);
  else {
    // Skip JSON-LD and inline scripts: they hold absolute https URLs or no URLs.
    const html = s.replace(/<script[\s\S]*?<\/script>/g, '');
    for (const m of html.matchAll(/\s(?:href|src|action|poster)=["']([^"']+)["']/g)) urls.push(m[1]);
    for (const m of html.matchAll(/\ssrcset=["']([^"']+)["']/g))
      for (const part of m[1].split(',')) urls.push(part.trim().split(/\s+/)[0]);
    for (const m of html.matchAll(/content=["']\d+;\s*url=([^"']+)/gi)) urls.push(m[1]);
  }
  for (const u of urls) {
    if (!u.startsWith('/') || u.startsWith('//')) continue;
    checked++;
    if (!exists(u)) broken.set(u, [...(broken.get(u) ?? []), f]);
  }
}

if (broken.size) {
  for (const [u, fs] of broken) console.log(`BROKEN ${u}  (in ${fs.length} file(s), e.g. ${fs[0]})`);
  console.log(`check-links: ${broken.size} broken of ${checked} checked`);
  process.exit(1);
}
console.log(`check-links: all ${checked} internal URLs resolve (base ${base})`);
