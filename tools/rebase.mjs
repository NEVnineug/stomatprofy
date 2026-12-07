// Prepare a built site (dist/) to be served from a sub-path, e.g. GitHub Pages
// project sites: https://<user>.github.io/<repo>/
//
//   node tools/rebase.mjs dist /stomatprofy/
//
// Every root-relative URL in HTML attributes (href, src, srcset, action, poster,
// data-*), meta-refresh redirects and CSS url() gets the prefix. External URLs,
// protocol-relative URLs and anchors are left as they are. Preview copies also
// get <meta name="robots" content="noindex"> so they do not compete in search
// with the real domain.
import { readFileSync, writeFileSync, readdirSync, statSync } from 'node:fs';
import { join, extname } from 'node:path';

const [dir = 'dist', rawBase = '/'] = process.argv.slice(2);
const base = ('/' + rawBase.replace(/^\/+|\/+$/g, '') + '/').replace(/^\/\/$/, '/');
if (base === '/') {
  console.log('rebase: base is "/", nothing to do');
  process.exit(0);
}

const walk = (d) =>
  readdirSync(d).flatMap((n) => {
    const p = join(d, n);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });

// "/x" -> "/base/x"; leaves "//cdn", "https://", "#a", "mailto:", already-prefixed paths.
const fix = (u) => (u.startsWith('/') && !u.startsWith('//') && !u.startsWith(base) ? base + u.slice(1) : u);

let files = 0;
for (const f of walk(dir)) {
  const ext = extname(f);
  if (ext !== '.html' && ext !== '.css') continue;
  let s = readFileSync(f, 'utf8');
  const before = s;
  if (ext === '.css') {
    s = s.replace(/url\((['"]?)(\/[^)'"]*)\1\)/g, (_, q, u) => `url(${q}${fix(u)}${q})`);
  } else {
    s = s
      .replace(/(\s(?:href|src|action|poster|data-[\w-]+)=)(["'])(\/[^"']*)\2/g, (_, a, q, u) => `${a}${q}${fix(u)}${q}`)
      .replace(/(\ssrcset=)(["'])([^"']*)\2/g, (_, a, q, v) =>
        `${a}${q}${v.replace(/(^|,\s*)(\/[^\s,]+)/g, (__, sep, u) => sep + fix(u))}${q}`,
      )
      .replace(/(content=["']\d+;\s*url=)(\/[^"']*)/gi, (_, a, u) => a + fix(u));
    if (!/<meta name="robots"/.test(s)) s = s.replace(/<head>/, '<head><meta name="robots" content="noindex">');
  }
  if (s !== before) {
    writeFileSync(f, s);
    files++;
  }
}
console.log(`rebase: ${files} files now served from ${base}`);
