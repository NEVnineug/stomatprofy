# Стоматпрофі — новий сайт клініки

Статичний сайт стоматологічної клініки «Стоматпрофі» (Львів, вул. Дорошенка, 31), побудований на основі змісту
https://stomatprofy.com.ua/ з новою структурою, дизайном і UX.

## Стек

- [Astro](https://astro.build) — статична генерація, нуль фреймворкового JS на клієнті (лише невеликі vanilla-скрипти).
- Шрифти Onest + Playfair Display (self-hosted через fontsource, кирилиця).
- Зображення — WebP у кількох розмірах з `srcset`, `width/height` і lazy-load (генеруються `sharp`).

## Команди

```bash
npm install
npm run dev       # локальна розробка: http://localhost:4321
npm run build     # збірка в dist/
npm run preview   # перегляд зібраного сайту
```

Вміст `dist/` — звичайні HTML/CSS/JS/зображення, їх можна викласти на будь-який хостинг (Netlify, Vercel,
Cloudflare Pages, nginx тощо).

## Перегляд на GitHub Pages

Workflow `.github/workflows/pages.yml` після кожного пушу збирає сайт і публікує його за адресою
https://nevnineug.github.io/stomatprofy/. Перед публікацією `tools/rebase.mjs` додає префікс `/stomatprofy/` до всіх
посилань, а `tools/check-links.mjs` зупиняє збірку, якщо якесь внутрішнє посилання чи зображення не існує.
Попередня копія закрита від індексації (`noindex`), щоб не конкурувати в пошуку з основним доменом.

Одноразове налаштування: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
Адресу для форми запису можна задати змінною репозиторію `PUBLIC_FORM_ENDPOINT`
(Settings → Secrets and variables → Actions → Variables).

## Форма запису

Форма (на сторінках і у спливному вікні «Записатися») надсилає JSON `POST` на адресу зі змінної середовища
`PUBLIC_FORM_ENDPOINT` під час збірки, наприклад Formspree, Basin або власний API:

```bash
PUBLIC_FORM_ENDPOINT=https://formspree.io/f/xxxxxxx npm run build
```

Поля: `name`, `phone`, `service`, `doctor`, `time`, `comment`, `consent`, `page`, `sentAt`. Якщо змінну не задано, форма відкриває
лист на `komanda@stomatprofy.com.ua` із заповненими даними.

## Структура

```
src/
  config.ts            контакти, графік, меню, страхові компанії
  data/*.json          послуги з прайсами, лікарі, асистенти, кейси, галерея (згенеровано)
  lib/data.ts          типи й хелпери; lib/faq.ts — часті запитання
  components/          Header (мега-меню), Footer, BookingForm/Dialog, PriceTable, BeforeAfter, Lightbox…
  layouts/Base.astro   SEO-теги, JSON-LD (Dentist), спільні діалоги
  pages/
    index.astro                    головна
    napriamky/index.astro          усі послуги + підбір за симптомом
    napriamky/[slug].astro         сторінка послуги: опис, прайс, лікарі, кейси, фото
    spetsialisty/index.astro       лікарі з фільтром за напрямом + асистенти
    spetsialisty/[slug].astro      профіль лікаря: освіта, сертифікати, кейси
    finansy/tsiny.astro            повний прайс з пошуком і фільтром категорій
    finansy/prohnoz.astro          прогноз лікування
    cases.astro                    клінічні кейси «до/після»
    photogallery.astro             галерея з категоріями
    pro-kliniku.astro, kontakty.astro, 404.astro, sitemap.xml.ts
tools/
  parse.py, build_data.py   HTML старого сайту → src/data/*.json
  images.mjs                завантаження й оптимізація зображень → public/img
```

URL-адреси сторінок послуг і лікарів збігаються зі старим сайтом. Старі `/assistants`, `/virtual-tour`, `/novyny`
переадресовуються (див. `astro.config.mjs`).

## Оновлення контенту

- Контакти, графік, меню — `src/config.ts`.
- Ціни, тексти послуг, лікарі — `src/data/*.json` (вручну) або повторним запуском конвеєра:
  `python3 tools/build_data.py <папка з raw JSON> .` → `npm run images`.
- Позиції прайсу з `"main": true` показуються у скороченому прайсі на сторінці послуги.

## Що варто перевірити клініці

- Прив'язку лікарів до напрямків (`doctors` у `tools/build_data.py`, `SERVICE_META`) — її визначено за посадами
  та біографіями лікарів.
- Адресу для форми запису (`PUBLIC_FORM_ENDPOINT`).
- Англійська та польська версії, а також розділ новин у цей сайт не перенесені.
