"""Parse the downloaded stomatprofy.com.ua pages into structured JSON."""
import json, re, sys, os
from bs4 import BeautifulSoup, NavigableString, Tag

SRC = sys.argv[1]  # dir with index.html and pages/
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

def soup(path):
    return BeautifulSoup(open(path, encoding='utf-8').read(), 'lxml')

def clean(t):
    t = t.replace('\xa0', ' ')
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.replace('`', '’').replace("'", '’')
    return t

def strip_itok(u):
    return re.sub(r'\?itok=.*$', '', u)

def orig_from_style(u):
    """/sites/default/files/styles/large/public/x/y.jpg.webp -> /sites/default/files/x/y.jpg"""
    u = strip_itok(u)
    m = re.match(r'/sites/default/files/styles/[^/]+/public/(.*)$', u)
    if m:
        p = m.group(1)
        p = re.sub(r'\.webp$', '', p) if re.search(r'\.(jpe?g|png|JPG|JPEG|PNG)\.webp$', p) else p
        return '/sites/default/files/' + p
    return u

SERVICES = [
    ('estetychna-stomatolohiia', 'napriamky_estetychna-stomatolohiia'),
    ('dytjacha-stomatologija', 'napriamky_dytjacha-stomatologija'),
    ('protezuvannia', 'napriamky_protezuvannia'),
    ('implantatsiia-kistkova-plastyka', 'napriamky_implantatsiia-kistkova-plastyka'),
    ('endodontiia', 'napriamky_endodontiia'),
    ('ortodontiia', 'napriamky_ortodontiia'),
    ('parodontolohiia', 'napriamky_parodontolohiia'),
    ('hnatolohiia', 'napriamky_hnatolohiia'),
]

def parse_price_table(table):
    """Return list of groups: {title, items:[{code,name,price,main,sub:[...]}]}"""
    groups = []
    cur = None
    parent = None
    for tr in table.find_all('tr'):
        tds = tr.find_all('td')
        if len(tds) < 2:
            continue
        cells = [clean(td.get_text(' ')) for td in tds]
        while len(cells) < 3:
            cells.append('')
        code, name, price = cells[0], cells[1], cells[2]
        if name == 'Послуга' and price.startswith('Ціна'):
            continue
        main = 'hidden-price' not in (tr.get('class') or [])
        is_header = bool(tr.find('span', style=re.compile('bd0000'))) or (
            tr.find('strong') and not code and not price)
        if is_header and not price:
            cur = {'title': name, 'items': []}
            groups.append(cur)
            parent = None
            continue
        if cur is None:
            cur = {'title': '', 'items': []}
            groups.append(cur)
        item = {'code': code, 'name': name, 'price': price, 'main': main}
        if not code:
            # parent row like "Цистектомія  від 6000" or a label like
            # "Встановлення імплантата Connect" -> variants follow
            item['children'] = []
            cur['items'].append(item)
            parent = item
            continue
        level = re.match(r'^(I{1,3}|IV|V|І{1,3})\s+(рівень|етап|клас)|^(I{1,3}|II, III і IV|V)\s+клас|^(Моляр|Премоляр|Ріжучий край)$', name)
        is_label_parent = parent is not None and not parent['price'] and not any(
            re.match(r'^(I{1,3})\s', c['name']) for c in parent['children'])
        if parent is not None and (level or name.startswith('-') or is_label_parent):
            parent['children'].append(item)
            continue
        parent = None
        cur['items'].append(item)
    return groups

def body_blocks(div):
    """Convert body field to a simple list of blocks."""
    blocks = []
    for el in div.children:
        if isinstance(el, NavigableString):
            t = clean(str(el))
            if t:
                blocks.append({'type': 'p', 'html': t})
            continue
        if not isinstance(el, Tag):
            continue
        if el.name in ('h2', 'h3', 'h4'):
            t = clean(el.get_text(' '))
            if t:
                blocks.append({'type': 'h', 'text': t})
        elif el.name in ('ul', 'ol'):
            items = [inline_html(li) for li in el.find_all('li', recursive=False)]
            blocks.append({'type': el.name, 'items': [i for i in items if i]})
        elif el.name == 'p' or el.name == 'div':
            h = inline_html(el)
            if not h:
                continue
            txt = clean(el.get_text(' '))
            st = el.find(['strong', 'b'])
            if st and clean(st.get_text(' ')) == txt and len(txt) < 140:
                blocks.append({'type': 'h', 'text': txt.rstrip(':')})
            else:
                blocks.append({'type': 'p', 'html': h})
        elif el.name == 'table':
            pass
    return blocks

def inline_html(el):
    out = []
    for c in el.children:
        if isinstance(c, NavigableString):
            out.append(str(c))
        elif isinstance(c, Tag):
            if c.name in ('strong', 'b'):
                out.append('<strong>' + clean(c.get_text(' ')) + '</strong>')
            elif c.name in ('em', 'i'):
                out.append('<em>' + clean(c.get_text(' ')) + '</em>')
            elif c.name == 'a':
                href = c.get('href', '')
                if href.startswith('/napriamky/') or href.startswith('/spetsialisty/'):
                    out.append(f'<a href="{href}">' + clean(c.get_text(' ')) + '</a>')
                else:
                    out.append(clean(c.get_text(' ')))
            elif c.name == 'br':
                out.append(' ')
            elif c.name == 'img':
                continue
            else:
                out.append(inline_html(c))
    h = ''.join(out).replace('\xa0', ' ')
    h = re.sub(r'\s+', ' ', h).strip()
    h = h.replace('`', '’').replace("'", '’')
    h = re.sub(r'\s+([,.;:])', r'\1', h)
    return h

services = []
for slug, fname in SERVICES:
    s = soup(f'{SRC}/pages/{fname}.html')
    art = s.find('article', class_='directions')
    title = clean(s.find('h1').get_text(' '))
    img = art.find('div', class_='field--name-field-image').find('img')['src']
    body = art.find('div', class_='field--name-body')
    blocks = body_blocks(body)
    # price block
    price_sec = None
    for sec in s.find_all('section'):
        h2 = sec.find('h2')
        if h2 and 'Послуги та їх вартість' in h2.get_text():
            price_sec = sec
            break
    groups = []
    for table in price_sec.find_all('table') if price_sec else []:
        groups += parse_price_table(table)
    meta_desc = s.find('meta', attrs={'name': 'description'})
    services.append({
        'slug': slug,
        'title': title,
        'metaTitle': clean(s.title.get_text()),
        'metaDescription': clean(meta_desc['content']) if meta_desc else '',
        'image': orig_from_style(img),
        'blocks': blocks,
        'prices': groups,
    })

json.dump(services, open(f'{OUT}/services.raw.json', 'w'), ensure_ascii=False, indent=1)

# ---------------- doctors
DOCS = ['olekshii-petro-vasylovych', 'olekshii-nataliia-petrivna', 'prokopiak-taisiia-ivanivna',
        'leshko-olena-borysivna', 'truskaveckyy-ostap-mykolayovych', 'dudych-olena-eduardivna',
        'kononov-sviatoslav-anatoliiovych', 'semen-natalja-vasylivna', 'semen-roman-romanovych',
        'papka-oksana-mihajlivna', 'kolos-andriy', 'yacyshyn-volodymyr-lyubomyrovych']
SHIFT1 = DOCS[:7]
doctors = []
for slug in DOCS:
    s = soup(f'{SRC}/pages/spetsialisty_{slug}.html')
    art = s.find('article', class_='spetsialisty')
    body = art.find('div', class_='field--name-body')
    name = clean(body.find('p', class_='doctor-uppercase-name').get_text(' ')) if body.find('p', class_='doctor-uppercase-name') else clean(s.find('h1').get_text(' '))
    role_el = body.find('p', class_='doctor-uppercase-dir')
    role = clean(role_el.get_text(' ')) if role_el else ''
    timeline = []
    for li in body.find_all('li'):
        red = li.find('span', class_='doctor-red')
        when = clean(red.get_text(' ')) if red else ''
        txt = clean(li.get_text(' '))
        if when and txt.startswith(when):
            txt = txt[len(when):].strip()
        txt = re.sub(r'^[–\-—]\s*', '', txt).strip()
        timeline.append({'when': when, 'text': txt})
    if not timeline:
        for p in body.find_all('p'):
            if 'doctor-uppercase' in ' '.join(p.get('class') or []):
                continue
            t = clean(p.get_text(' '))
            if t:
                m = re.match(r'^((?:[Зз]\s)?\d{4}(?:\s?[-–]\s?\d{4})?\s*(?:р\.|рр\.)?)\s*[-–—]?\s*(.*)$', t)
                if m:
                    timeline.append({'when': m.group(1).strip(), 'text': m.group(2).strip()})
                else:
                    timeline.append({'when': '', 'text': t})
    photo_div = art.find('div', class_='field--name-field-doctor-mainphoto')
    photo = photo_div.find('img')['src'] if photo_div else ''
    cit = art.find('div', class_='field--name-field-citation')
    quote = clean(cit.get_text(' ')).strip('"“”«» ') if cit else ''
    certs = [orig_from_style(i['src']) for i in art.select('.certificates-slider img')]
    cases = []
    doctors.append({
        'slug': slug, 'name': name, 'role': role, 'timeline': timeline, 'photo': strip_itok(photo),
        'quote': quote, 'certificates': certs, 'shift': 1 if slug in SHIFT1 else 2,
    })
json.dump(doctors, open(f'{OUT}/doctors.raw.json', 'w'), ensure_ascii=False, indent=1)

# ---------------- assistants
s = soup(f'{SRC}/pages/assistants.html')
assistants = []
main = s.find('main') or s
for img in s.select('img'):
    src = img.get('src', '')
    if '/2023-03/' not in src:
        continue
    box = img.find_parent(['div', 'article'])
    while box is not None and len(clean(box.get_text(' '))) < 40:
        box = box.find_parent(['div', 'article'])
    txt = [clean(t) for t in box.stripped_strings]
    assistants.append({'photo': strip_itok(src), 'text': txt})
json.dump(assistants, open(f'{OUT}/assistants.raw.json', 'w'), ensure_ascii=False, indent=1)

# ---------------- gallery
gal = {}
for f in sorted(os.listdir(f'{SRC}/pages')):
    if not f.startswith('gal_'):
        continue
    cat = f[4:-5]
    s = soup(f'{SRC}/pages/{f}')
    h1 = s.find('h1')
    imgs = []
    for a in s.find_all('a', href=True):
        h = a['href']
        if 'imageaccess_photogallery/' in h and '/styles/' not in h:
            p = re.sub(r'^https?://[^/]+', '', h)
            if p not in imgs:
                imgs.append(p)
    gal[cat] = {'title': clean(h1.get_text(' ')) if h1 else cat, 'images': imgs}
json.dump(gal, open(f'{OUT}/gallery.raw.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(services), len(doctors), len(assistants), {k: len(v['images']) for k, v in gal.items()})
