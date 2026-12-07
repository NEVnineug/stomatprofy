// Downloads the original photos listed in tools/images.manifest.json from the
// current site and writes responsive WebP variants to public/img/<kind>/<name>-<w>.webp.
// Also writes src/data/images.json with intrinsic sizes for width/height attributes.
//
// Usage: npm run images   (needs network access to stomatprofy.com.ua)
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import sharp from 'sharp';

const ORIGIN = 'https://stomatprofy.com.ua';
const root = join(dirname(new URL(import.meta.url).pathname), '..');
const manifest = JSON.parse(readFileSync(join(root, 'tools/images.manifest.json'), 'utf8'));
const cacheDir = join(root, '.cache/img-src');

const SIZES = {
  hero: [800, 1400, 2200],
  services: [640, 1200],
  doctors: [480, 960],
  certificates: [360, 1200],
  cases: [640, 1200],
  gallery: [480, 1400],
  team: [400, 800],
};
const QUALITY = { hero: 72, gallery: 70, certificates: 70 };

const out = {};
const entries = Object.entries(manifest);
let i = 0;
for (const [src, { kind, name }] of entries) {
  i++;
  const ext = src.split('.').pop().toLowerCase();
  const cached = join(cacheDir, kind, `${name}.${ext}`);
  mkdirSync(dirname(cached), { recursive: true });
  if (!existsSync(cached)) {
    execFileSync('curl', ['-sSfL', '-A', 'Mozilla/5.0', '-o', cached, ORIGIN + encodeURI(src)]);
  }
  const dir = join(root, 'public/img', kind);
  mkdirSync(dir, { recursive: true });
  const img = sharp(cached, { failOn: 'none' }).rotate();
  const meta = await img.metadata();
  // EXIF orientations 5–8 swap width and height
  const swap = (meta.orientation ?? 1) >= 5;
  const w0 = swap ? meta.height : meta.width;
  const h0 = swap ? meta.width : meta.height;
  const widths = [];
  for (const w of SIZES[kind]) {
    const width = Math.min(w, w0);
    if (widths.includes(width)) continue;
    widths.push(width);
    const file = join(dir, `${name}-${width}.webp`);
    if (!existsSync(file)) {
      await sharp(cached, { failOn: 'none' })
        .rotate()
        .resize({ width, withoutEnlargement: true })
        .webp({ quality: QUALITY[kind] ?? 76, effort: 5 })
        .toFile(file);
    }
  }
  out[`/img/${kind}/${name}`] = { w: w0, h: h0, widths };
  if (i % 25 === 0) console.log(`${i}/${entries.length}`);
}
// Hand-picked crops (e.g. a portrait frame from a panoramic hero photo).
// centerX is the horizontal centre of the crop in 0..1, ratio = width / height.
const CROPS = [{ from: 'hero/slide-7.jpg', to: 'hero/portrait', centerX: 0.79, ratio: 4 / 4.6, widths: [560, 1000] }];
for (const c of CROPS) {
  const file = join(cacheDir, c.from);
  const meta = await sharp(file).metadata();
  const h = meta.height;
  const w = Math.round(h * c.ratio);
  const left = Math.max(0, Math.min(meta.width - w, Math.round(meta.width * c.centerX - w / 2)));
  const widths = [];
  for (const tw of c.widths) {
    const width = Math.min(tw, w);
    widths.push(width);
    await sharp(file)
      .extract({ left, top: 0, width: w, height: h })
      .resize({ width })
      .webp({ quality: 78, effort: 5 })
      .toFile(join(root, 'public/img', `${c.to}-${width}.webp`));
  }
  out[`/img/${c.to}`] = { w, h, widths };
}
writeFileSync(join(root, 'src/data/images.json'), JSON.stringify(out, null, 1));
console.log('done', entries.length);
