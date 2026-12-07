import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://stomatprofy.com.ua',
  trailingSlash: 'ignore',
  build: { format: 'directory' },
  compressHTML: true,
  // Old URLs of the previous site that have no 1:1 page any more.
  redirects: {
    '/assistants': '/spetsialisty/#asystenty',
    '/virtual-tour': '/photogallery/',
    '/novyny': '/',
    '/pro-nas': '/pro-kliniku/',
    '/finansy': '/finansy/tsiny/',
  },
});
