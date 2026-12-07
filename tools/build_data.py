"""Build the site's data files (src/data/*.json) from the raw scrape (tools/parse.py output).

Usage: python3 tools/build_data.py <raw_dir> <repo_root>

The original copy is kept, but split into titled sections, with typos and
keyword-stuffing ("Вініри Львів", "протезування зубів Львів") cleaned up.
"""
import json, re, sys, os

RAW, ROOT = sys.argv[1], sys.argv[2]
OUT = os.path.join(ROOT, 'src', 'data')
os.makedirs(OUT, exist_ok=True)

services_raw = {s['slug']: s for s in json.load(open(f'{RAW}/services.raw.json'))}
doctors_raw = json.load(open(f'{RAW}/doctors.raw.json'))
assistants_raw = json.load(open(f'{RAW}/assistants.raw.json'))
gallery_raw = json.load(open(f'{RAW}/gallery.raw.json'))

images = {}  # source path -> {name, kind}

def img(src, kind, name):
    """Register an image for the pipeline and return its public base path."""
    images[src] = {'kind': kind, 'name': name}
    return f'/img/{kind}/{name}'

FIXES = [
    ('Вініри Львів бувають', 'Вініри бувають'),
    ('Реставрація зубів у Львові з допомогою вінірів', 'Реставрація зубів за допомогою вінірів'),
    ('Процедура відбілювання зубів Львів - ось з чим', 'Відбілювання — ось із чим'),
    ('відбілювання зубів у Львові та інші процедури', 'відбілювання та інші процедури'),
    ('професійна реставрація зубів має виконуватись виключно в клініці, зрештою як і відбілення зубів',
     'професійне відбілювання, як і реставрація, має виконуватися виключно в клініці'),
    ('Протезування зубів у Львові зазвичай є', 'Протезування зазвичай є'),
    ('Саме етапу протезування зубів Львів пацієнт', 'Саме на етап протезування пацієнт'),
    ('Результат успішного протезування зубів Львів залежить', 'Результат протезування залежить'),
    ('основна мета успішного протезування зубів Львів полягає', 'основна мета протезування полягає'),
    ('Протезування зубів у Львові передбачає використання саме таких матеріалів.',
     'Саме такі матеріали ми використовуємо в роботі.'),
    ('Ендодонтія Львів - розділ', 'Ендодонтія — розділ'),
    ('Головна мета лікування каналів у Львові передбачає', 'Головна мета лікування каналів —'),
    ('ендодонтичне лікування каналів у Львові проводять', 'ендодонтичне лікування проводять'),
    ('шо дозволить', 'що дозволяє'),
    ('стамотологічній', 'стоматологічній'),
    ('Більшість стоматологічних клінік у Львові на сьогоднішній день', 'Більшість клінік сьогодні'),
    ('Робота лікаря ортодонта у Львові вимагає', 'Робота лікаря-ортодонта вимагає'),
    ('У Львові сучасна стоматологія має широкі можливості для проведення цих лікувальних дій. ', ''),
    ('Завдання отодонтії', 'Завдання ортодонтії'),
    ('правильний прикус Лікарю', 'правильний прикус. Лікарю'),
    ('металеві брекети у Львові', 'металеві брекети'),
    ('Ціна на брекети у Львові залежить', 'Ціна брекетів залежить'),
    ('пародонтозуу Львовібільш', 'пародонтозу більш'),
    ('хірургічного лікування пародонту у Львові досить', 'хірургічного лікування пародонту досить'),
    ('хірургічному лікуванню пародонтозу у Львові можна', 'хірургічному лікуванню пародонтозу можна'),
    ('естетичної стоматології у Львові, яка', 'естетичної стоматології, який'),
    ('До группи', 'До групи'),
    ('імплантант', 'імплантат'),
    ('Імплантація зубів налічує два методи таких операцій', 'Існує два методи таких операцій'),
    ('Дентальна імплантація зубів у м. Львів представлена на найвищому рівні. ', ''),
    ('дитинною', 'дитиною'),
    ('маю здатність', 'мають здатність'),
    ('зявляються', 'з’являються'),
    ('“добрій тьоті”', '«добрій тьоті»'),
    ('Звертаючи увагу', 'Зважаючи'),
    ('здоровя', 'здоров’я'),
    (' - ', ' — '),
    ('E - Max', 'E-max'),
    ('телерентгенограмм', 'телерентгенограм'),
    (':)', ''),
]

def fix(t):
    for a, b in FIXES:
        t = t.replace(a, b)
    t = re.sub(r'\s+', ' ', t).strip()
    t = t.replace('“', '«').replace('”', '»')
    return t

def paras(slug):
    return [fix(b['html']) for b in services_raw[slug]['blocks'] if b['type'] == 'p']

# ----------------------------------------------------------------- services
SERVICE_META = {
    'estetychna-stomatolohiia': dict(
        name='Естетична стоматологія', short='Естетика', icon='sparkle',
        h1='Естетична стоматологія: реставрація, вініри, відбілювання',
        lead='Гармонія «рожевої» і «білої» естетики: природний колір, форма зубів і контур ясен, які плануються ще до початку реставрації.',
        card='Реставрації, вініри, професійна гігієна та відбілювання — після якісного лікування зубів і ясен.',
        priceFrom=('Пломба фотополімерна', 'від 1 200'),
        facts=[('1 візит', 'щоб отримати прямий композитний вінір'), ('до 10 тонів', 'світлішими — відбілювання гелями'),
               ('≈ 1 година', 'триває лазерне відбілювання')],
        sections=[('Рожево-біла естетика', [0]), ('Вініри: прямі та непрямі', [1, 2, 3]),
                  ('Відбілювання — лише після лікування', [4, 5]),
                  ('Методи відбілювання', [6, 7, 8], 'cards'), ('Вирівнювання без брекетів', [9])],
        cardTitles={6: 'Airflow', 7: 'Лазерне відбілювання', 8: 'Відбілювання гелями'},
        doctors=['kolos-andriy', 'kononov-sviatoslav-anatoliiovych', 'prokopiak-taisiia-ivanivna', 'papka-oksana-mihajlivna', 'dudych-olena-eduardivna'],
        cases=['case3'],
        gallery='estetychna-stomatologiya',
    ),
    'dytjacha-stomatologija': dict(
        name='Дитяча стоматологія', short='Дітям', icon='child',
        h1='Дитяча стоматологія: лікування молочних зубів',
        lead='Лікування молочних зубів має свої особливості, а маленькі пацієнти — особливі. Тому дитячий стоматолог у нас — ще й трохи психолог.',
        card='Адаптація, профілактика, лікування молочних зубів і, за потреби, лікування уві сні з анестезіологом.',
        priceFrom=('Контрольний огляд', '500'),
        facts=[('раз на 2–3 міс.', 'рекомендовані профілактичні огляди'), ('у формі гри', 'адаптаційна підготовка дитини'),
               ('з анестезіологом', 'премедикація і супровід за потреби')],
        sections=[('Перший візит, що запам’ятається', [0]), ('Коли варто почати', [1, 2]),
                  ('Чому дитяча стоматологія — окремий напрям', [3]), ('Профілактика: «світлий» карієс, герметизація, фторування', [4])],
        doctors=['leshko-olena-borysivna'],
        cases=[],
        gallery='dytyacha-stomatologiya',
    ),
    'protezuvannia': dict(
        name='Протезування', short='Протезування', icon='crown',
        h1='Протезування зубів, зокрема на імплантатах',
        lead='Завершальний етап комплексної реабілітації, що стабілізує результат усієї команди. Естетика тут завжди підкріплена функцією.',
        card='Коронки, вкладки, вініри E-max і CERCON, знімні протези та конструкції на імплантатах.',
        priceFrom=('Коронка', 'від 5 000'),
        facts=[('E-max', 'безметалева прес-кераміка, ідентична емалі'), ('воскове моделювання', 'бачите результат ще до початку лікування'),
               ('індивідуальні абатменти', 'точне прилягання ясен до коронки')],
        stepTitles={1: 'Діагностичні моделі', 4: 'Форма зубних рядів'},
        sections=[('Завершальний етап реабілітації', [0]), ('Діагностика перед протезуванням', [1, 2, 3, 4, 5], 'steps'),
                  ('Матеріали: кераміка E-max', [6]), ('Протезування на імплантатах', [7])],
        doctors=['truskaveckyy-ostap-mykolayovych', 'kononov-sviatoslav-anatoliiovych', 'semen-roman-romanovych', 'kolos-andriy', 'yacyshyn-volodymyr-lyubomyrovych'],
        cases=['case1', 'case2', 'case3'],
        gallery='protezuvannya',
    ),
    'implantatsiia-kistkova-plastyka': dict(
        name='Імплантація', short='Імплантація', icon='implant',
        h1='Дентальна імплантація та кісткова пластика',
        lead='Найсучасніший метод відновлення втрачених зубів. Хірург, ортопед і технік планують положення імплантата разом — від цього залежить результат протезування.',
        card='Імплантати Nobel Biocare, Alpha Dent, Global-D, INNO, Connect; синус-ліфтинг і кісткова пластика.',
        priceFrom=('Імплантат (I етап)', 'від 17 000'),
        facts=[('50+ років', 'титан використовується в імплантології'), ('навігаційний шаблон', 'для точного позиціонування'),
               ('медикаментозний сон', 'складні втручання — з анестезіологом')],
        sections=[('Що таке дентальний імплантат', [0, 1]), ('Позиціонування та системи імплантатів', [2, 3]),
                  ('Кісткова пластика', [4]), ('Синус-ліфтинг: закритий і відкритий', [5]),
                  ('Порівняння методів', [6, 7], 'cards'), ('Команда', [8])],
        cardTitles={6: 'Закритий синус-ліфтинг', 7: 'Відкритий синус-ліфтинг'},
        doctors=['olekshii-petro-vasylovych', 'truskaveckyy-ostap-mykolayovych', 'semen-roman-romanovych'],
        cases=['case4', 'case2', 'case1'],
        gallery='implantaciya',
    ),
    'endodontiia': dict(
        name='Ендодонтія', short='Ендодонтія', icon='root',
        h1='Ендодонтія: лікування кореневих каналів під мікроскопом',
        lead='Вилікуваний ендодонтичним методом зуб може функціонувати все життя. Тому ми не поспішаємо з видаленням — здоровий відновлений зуб завжди кращий за штучний.',
        card='Первинне та повторне лікування каналів під мікроскопом, біокераміка, усунення ускладнень.',
        priceFrom=('Лікування одного каналу', 'від 2 200'),
        facts=[('75%', 'втрат зубів після лікування — через неякісне пломбування каналів'), ('1–3 візити', 'зазвичай потрібно для лікування'),
               ('мікроскоп', 'у кожному лікуванні в ендодонтиста')],
        sections=[('Що лікує ендодонтія', [0, 1]), ('Як проходить лікування', [2]),
                  ('Пломбування каналів — найвідповідальніший етап', [3, 4])],
        quoteIndex=5,
        doctors=['prokopiak-taisiia-ivanivna', 'papka-oksana-mihajlivna'],
        cases=[],
        gallery='endodontiya',
    ),
    'ortodontiia': dict(
        name='Ортодонтія', short='Ортодонтія', icon='braces',
        h1='Ортодонтія: брекет-системи та елайнери',
        lead='Рівні зуби й правильний прикус — для дітей і дорослих. Ортодонтія часто стає незамінним етапом комплексної реабілітації.',
        card='Металеві, керамічні та самолігуючі брекети, елайнери, апарат MARPE, підготовка до протезування.',
        priceFrom=('Брекет-система (1 щелепа)', 'від 32 000'),
        facts=[('самолігуючі', 'металеві та керамічні брекет-системи'), ('елайнери', 'прозорі капи замість брекетів'),
               ('MARPE', 'розширення щелепи на мікроімплантах')],
        sections=[('Що таке ортодонтія', [0]), ('Ортодонтія для дорослих', [1]),
                  ('Ортодонтична підготовка до протезування', [2]), ('Мета лікування', [3]), ('Види брекет-систем', [4])],
        doctors=['olekshii-nataliia-petrivna', 'semen-natalja-vasylivna'],
        cases=[],
        gallery='ortodontiya',
    ),
    'parodontolohiia': dict(
        name='Пародонтологія', short='Пародонтологія', icon='gum',
        h1='Пародонтологія: лікування ясен і професійна гігієна',
        lead='Здорові прикріплені ясна — фундамент для власних зубів, імплантатів і ортопедичних конструкцій.',
        card='Лікування пародонтиту, кюретаж, клаптеві операції, лазер, вектор-терапія, естетика ясен.',
        priceFrom=('Консультація пародонтолога', '1 000'),
        facts=[('після 35 років', 'захворювання пародонту трапляються майже в кожного'), ('лазер', 'для обробки пародонтальних кишень'),
               ('вектор-терапія', 'делікатне очищення кореневих поверхонь')],
        sections=[('Що таке пародонтит', [0, 1]), ('Хірургічна пародонтологія', [2, 3]),
                  ('Естетична пародонтологія', [4]), ('Терапевтична пародонтологія', [5, 6])],
        doctors=['dudych-olena-eduardivna', 'olekshii-petro-vasylovych'],
        cases=[],
        gallery='parodontologiya',
    ),
    'hnatolohiia': dict(
        name='Гнатологія', short='Гнатологія', icon='jaw',
        h1='Гнатологія: діагностика і корекція змикання зубів',
        lead='Стабільність будь-якого результату в стоматології залежить від правильної оклюзії. Гнатологія об’єднує фахівців різних напрямів навколо пацієнта.',
        card='Функціональна діагностика, артикулятор, лицьова дуга, кондилографія, лікувальні шини.',
        priceFrom=('Консультація гнатолога', '1 200'),
        facts=[('артикулятор', 'відтворює рухи вашої нижньої щелепи'), ('лицьова дуга', 'точна орієнтація діагностичних моделей'),
               ('ТРГ', 'цефалометричний аналіз прикусу')],
        sections=[('Що вивчає гнатологія', [0]), ('Чому важливе правильне змикання', [1]),
                  ('Артикулятор і воскове моделювання', [2]), ('Рентгенологічна діагностика', [3])],
        doctors=['truskaveckyy-ostap-mykolayovych', 'kononov-sviatoslav-anatoliiovych', 'semen-roman-romanovych'],
        cases=[],
        gallery='gnatologiya',
    ),
}

SYMPTOMS_IN = {
    'hnatolohiia': ['Головний біль або біль у шиї без явної причини', 'Клацання у скронево-нижньощелепному суглобі',
                    'Дискомфорт після протезування чи пломбування', 'Перенапруження жувальних м’язів'],
    'parodontolohiia': ['Кровоточивість ясен', 'Рухливість зубів', 'Рецесії — оголення шийок зубів',
                        'Підготовка до імплантації чи протезування'],
    'endodontiia': ['Біль, що підсилюється від гарячого чи холодного', 'Запалення навколо кореня зуба',
                    'Неякісне попереднє лікування каналів', 'Зуб, який пропонують видалити'],
    'ortodontiia': ['Скупченість або нерівні зуби', 'Неправильний прикус', 'Підготовка до протезування',
                    'Бажання вирівняти зуби непомітно — елайнерами'],
    'implantatsiia-kistkova-plastyka': ['Відсутність одного чи кількох зубів', 'Повна втрата зубів на щелепі',
                                        'Недостатній об’єм кісткової тканини', 'Незручні знімні протези'],
    'protezuvannia': ['Зруйновані або втрачені зуби', 'Старі реставрації, що не відповідають кольору',
                      'Протезування на імплантатах', 'Порушення жувальної функції'],
    'dytjacha-stomatologija': ['Перший візит до стоматолога', 'Профілактика карієсу: герметизація, фторування',
                               'Лікування молочних зубів', 'Страх перед лікуванням'],
    'estetychna-stomatolohiia': ['Потемніння, сколи, тріщини емалі', 'Бажання світлішої усмішки',
                                 'Невідповідність кольору реставрацій', 'Нерівний контур ясен'],
}

def number_strip(t):
    return re.sub(r'^\d+\.\s*', '', t)

def split_title(t):
    """'Воскове моделювання. Спосіб...' -> ('Воскове моделювання', 'Спосіб...')"""
    m = re.match(r'^([^.]{3,60})\.\s+(.*)$', t)
    return (m.group(1), m.group(2)) if m else ('', t)

def strip_lead_name(t, name):
    """'Відбілювання зубів Airflow — один з ...' -> 'Один з ...' when card title says it."""
    return t

def price_items_clean(groups):
    out = []
    for g in groups:
        items = []
        for it in g['items']:
            d = {'code': it['code'], 'name': fix(it['name']).replace(' — ', ' – '), 'price': it['price'], 'main': it['main']}
            if it.get('children'):
                d['children'] = [{'code': c['code'], 'name': fix(c['name']).lstrip('- ').strip(), 'price': c['price']}
                                 for c in it['children']]
            items.append(d)
        out.append({'title': g['title'], 'items': items})
    return out

services = []
for slug, m in SERVICE_META.items():
    raw = services_raw[slug]
    ps = paras(slug)
    sections = []
    used = set()
    for sec in m['sections']:
        title, idx = sec[0], sec[1]
        kind = sec[2] if len(sec) > 2 else 'text'
        used.update(idx)
        if kind == 'cards':
            items = []
            for i in idx:
                t = ps[i]
                ct = m.get('cardTitles', {}).get(i, '')
                # drop the repeated "<Name> — " prefix from the paragraph
                t2 = re.sub(r'^[^—]{3,60}—\s*', '', t) if ct and '—' in t[:70] else t
                t2 = t2[0].upper() + t2[1:]
                items.append({'title': ct, 'text': t2})
            sections.append({'title': title, 'kind': 'cards', 'items': items})
        elif kind == 'steps':
            items = []
            for i in idx:
                t = number_strip(ps[i])
                head, body = split_title(t)
                over = m.get('stepTitles', {}).get(i)
                if over:
                    head, body = over, t
                items.append({'title': head, 'text': body})
            # protezuvannia: first paragraph ends with "в яку входять:" -> keep as intro in previous section
            sections.append({'title': title, 'kind': 'steps', 'items': items})
        else:
            sections.append({'title': title, 'kind': 'text', 'paragraphs': [ps[i] for i in idx]})
    quote = ps[m['quoteIndex']] if 'quoteIndex' in m else ''
    if 'quoteIndex' in m:
        used.add(m['quoteIndex'])
    missing = set(range(len(ps))) - used
    assert not missing, (slug, missing)
    services.append({
        'slug': slug, 'name': m['name'], 'short': m['short'], 'icon': m['icon'],
        'h1': m['h1'], 'lead': m['lead'], 'card': m['card'],
        'seoTitle': raw['title'], 'seoDescription': m['lead'],
        'priceFrom': {'label': m['priceFrom'][0], 'value': m['priceFrom'][1]},
        'facts': [{'value': a, 'label': b} for a, b in m['facts']],
        'symptoms': SYMPTOMS_IN[slug],
        'sections': sections, 'quote': quote,
        'image': img(raw['image'], 'services', slug),
        'doctors': m['doctors'], 'cases': m['cases'], 'gallery': m['gallery'],
        'prices': price_items_clean(raw['prices']),
    })

# protezuvannia: the 1st section paragraph ends with "в яку входять:" -> fine as lead-in to steps.

# ------------------------------------------------------------------ doctors
DOC_EXTRA = {
    'olekshii-petro-vasylovych': dict(short='Олекшій Петро', title='Хірург, доктор медичних наук', since=1994, badges=['Доктор медичних наук', 'Співзасновник клініки']),
    'olekshii-nataliia-petrivna': dict(short='Олекшій Наталія', title='Ортодонт', since=2022, badges=[]),
    'prokopiak-taisiia-ivanivna': dict(short='Ясенівка Таїсія', title='Терапевт, ендодонт', since=2007, badges=[]),
    'leshko-olena-borysivna': dict(short='Лешко Олена', title='Терапевт, дитячий стоматолог', since=1996, badges=[]),
    'truskaveckyy-ostap-mykolayovych': dict(short='Трускавецький Остап', title='Ортопед, хірург', since=2019, badges=['Член ITI', 'Викладач кафедри ортопедичної стоматології']),
    'dudych-olena-eduardivna': dict(short='Дудич Олена', title='Лікар-гігієніст', since=2019, badges=[]),
    'kononov-sviatoslav-anatoliiovych': dict(short='Кононов Святослав', title='Ортопед', since=2024, badges=['Співзасновник клініки']),
    'semen-natalja-vasylivna': dict(short='Семен Наталія', title='Ортодонт', since=1995, badges=[]),
    'semen-roman-romanovych': dict(short='Семен Роман', title='Ортопед, хірург', since=1995, badges=[]),
    'papka-oksana-mihajlivna': dict(short='Папка Оксана', title='Терапевт, ендодонт', since=1996, badges=[]),
    'kolos-andriy': dict(short='Колос Андрій', title='Терапевт, ортопед', since=2020, badges=[]),
    'yacyshyn-volodymyr-lyubomyrovych': dict(short='Яцишин Володимир', title='Зубний технік', since=2016, badges=['Досвід у LABO Piotr Kunicki, Варшава']),
}
DOC_CASES = {
    'olekshii-petro-vasylovych': ['case4', 'case2'],
    'kononov-sviatoslav-anatoliiovych': ['case2', 'case1'],
    'truskaveckyy-ostap-mykolayovych': ['case3'],
}
doc_services = {}
for s in services:
    for d in s['doctors']:
        doc_services.setdefault(d, []).append(s['slug'])

doctors = []
for d in doctors_raw:
    slug = d['slug']
    e = DOC_EXTRA[slug]
    tl = []
    for t in d['timeline']:
        text = fix(t['text']).replace('«Stomatprofy»', '«Стоматпрофі»').replace('"Stomatprofy"', '«Стоматпрофі»')
        text = text.replace('«Stomatprofy».', '«Стоматпрофі».').replace('"Стоматпрофі"', '«Стоматпрофі»')
        text = re.sub(r'«Stomatprofy[”"]', '«Стоматпрофі»', text)
        text = text.replace('"Монада"', '«Монада»').replace('“Стоматологія ортопедична”', '«Стоматологія ортопедична»')
        text = text.replace('«ММ»', '«ММ»').replace('"ММ"', '«ММ»')
        text = re.sub(r'^\.\s*', '', text)
        when = t['when'].replace('р.', 'р.').strip()
        when = re.sub(r'^з\s', 'З ', when)
        if text in ('.', ''):
            continue
        text = re.sub(r'"([^"]+)"', r'«\1»', text)
        text = text.replace('клініки Stomatprofy', 'клініки «Стоматпрофі»').replace('клінікою Стоматпрофі', 'клінікою «Стоматпрофі»')
        text = re.sub(r'\s+([.,;:])', r'\1', text).strip()
        if not text.endswith('.'):
            text += '.'
        when = re.sub(r'(\d)\s*(р\.|рр\.)', r'\1 \2', when)
        when = re.sub(r'(\d{2,4})\s*[-–]\s*(\d{2,4})', r'\1–\2', when)
        tl.append({'when': when, 'text': text[0].upper() + text[1:]})
    # yacyshyn: "З 2002 р. - приватна практика" + stray "." handled above
    photo = d['photo']
    photo_path = img(photo, 'doctors', slug) if photo else ''
    certs = [img(c, 'certificates', f'{slug}-{i + 1:02d}') for i, c in enumerate(d['certificates'])]
    doctors.append({
        'slug': slug, 'name': d['name'], 'short': e['short'], 'role': d['role'], 'title': e['title'],
        'since': e['since'], 'badges': e['badges'], 'shift': d['shift'],
        'timeline': tl, 'quote': fix(d['quote']).strip('"«» '), 'photo': photo_path,
        'certificates': certs, 'services': doc_services.get(slug, []), 'cases': DOC_CASES.get(slug, []),
    })

# ---------------------------------------------------------------- assistants
assistants = []
ASSIST_SLUG = {'kunovska_0': 'mysko', 'nalyvajko_0': 'nalyvajko', 'novohatko_0': 'novohatko', 'shvaguliak_0': 'shvahuliak', 'jartys_0': 'jartys'}
for a in assistants_raw:
    base = os.path.splitext(os.path.basename(a['photo']))[0]
    txt = a['text']
    name = txt[0]
    rest = ' '.join(txt[1:])
    rest = rest.replace('"Стоматпрофі"', '«Стоматпрофі»').replace('"Монада"', '«Монада»').replace('"Медик"', '«Медик»')
    rest = re.sub(r'\s+', ' ', rest)
    m = re.match(r'^(.*?)\s+(З \d{4}.*)$', rest)
    edu, work = (m.group(1), m.group(2)) if m else (rest, '')
    edu = edu.strip()
    if not edu.endswith('.'):
        edu += '.'
    work = work.replace('працюю', 'працює').replace(' (м. Львів)', '').strip().rstrip('.') + '.'
    since = re.search(r'З (\d{4})', work)
    assistants.append({'name': name, 'education': edu, 'since': int(since.group(1)) if since else None,
                       'photo': img(a['photo'], 'team', ASSIST_SLUG.get(base, base))})

# -------------------------------------------------------------------- cases
cases = [
    {'id': 'case4', 'title': 'Комплексна імплантація верхньої щелепи', 'patient': 'Жінка, 60 років',
     'problem': 'Відсутність зубів верхньої щелепи, необхідність відновлення цілісності зубного ряду та жувальної функції.',
     'treatment': ['Встановлення дентальних імплантатів Alpha Dent (Німеччина) на верхній щелепі', 'Одномоментне проведення хірургічного втручання', 'Лікування в умовах медикаментозного сну'],
     'result': 'Встановлено дентальні імплантати для подальшого відновлення втрачених зубів верхньої щелепи та повноцінної реабілітації зубного ряду.',
     'duration': '', 'services': ['implantatsiia-kistkova-plastyka'], 'doctors': ['olekshii-petro-vasylovych'],
     'pairs': [['/sites/default/files/case/case4_before1.jpg', '/sites/default/files/case/case3_after1_0.jpg']]},
    {'id': 'case3', 'title': 'Реабілітація усмішки керамічними вінірами', 'patient': 'Жінка, 30 років',
     'problem': 'Незадовільна естетика усмішки через невідповідність кольору та форми старих керамічних реставрацій.',
     'treatment': ['Заміна 4 керамічних реставрацій', 'Професійне відбілювання зубів', 'Встановлення 4 керамічних вінірів'],
     'result': 'Гармонійна природна усмішка, єдиний відтінок зубів та покращена естетика фронтальної ділянки.',
     'duration': '', 'services': ['estetychna-stomatolohiia', 'protezuvannia'], 'doctors': ['truskaveckyy-ostap-mykolayovych'],
     'pairs': [['/sites/default/files/case/case3_before1.jpg', '/sites/default/files/case/case3_after1.jpg'],
               ['/sites/default/files/case/case3_before2.jpg', '/sites/default/files/case/case3_after2.jpg']]},
    {'id': 'case2', 'title': 'Реабілітація усмішки на імплантатах', 'patient': 'Жінка, 52 роки',
     'problem': 'Порушення естетики усмішки та жувальної функції.',
     'treatment': ['Видалення безнадійних зубів', 'Встановлення 6 імплантатів', 'Протезування цирконієвими конструкціями на гвинтовій фіксації'],
     'result': 'Гармонійна усмішка, повноцінна жувальна функція та впевненість у собі.',
     'duration': '4 місяці', 'services': ['implantatsiia-kistkova-plastyka', 'protezuvannia'], 'doctors': ['olekshii-petro-vasylovych', 'kononov-sviatoslav-anatoliiovych'],
     'pairs': [['/sites/default/files/case/case2_before1.jpg', '/sites/default/files/case/case2_after1.jpg'],
               ['/sites/default/files/case/case2_before2.jpg', '/sites/default/files/case/case2_after2.jpg']]},
    {'id': 'case1', 'title': 'Повне відновлення зубного ряду', 'patient': 'Жінка, 56 років',
     'problem': 'Відсутність та руйнування зубів, порушення естетики та жувальної функції.',
     'treatment': ['Видалення зруйнованих зубів', 'Імплантація на обох щелепах', 'Встановлення цирконієвих протезів на гвинтовій фіксації'],
     'result': 'Відновлена естетика усмішки, жувальна функція та впевненість у собі.',
     'duration': '4 місяці', 'services': ['implantatsiia-kistkova-plastyka', 'protezuvannia'], 'doctors': ['kononov-sviatoslav-anatoliiovych'],
     'pairs': [['/sites/default/files/case/case1_before01.jpg', '/sites/default/files/case/case1_after1.jpg'],
               ['/sites/default/files/case/case1_before02.jpg', '/sites/default/files/case/case1_after2.jpg']]},
]
for c in cases:
    c['pairs'] = [{'before': img(b, 'cases', f"{c['id']}-{i + 1}-before"), 'after': img(a, 'cases', f"{c['id']}-{i + 1}-after")}
                  for i, (b, a) in enumerate(c['pairs'])]

# ------------------------------------------------------------------ gallery
GAL_ORDER = ['komanda', 'implantaciya', 'endodontiya', 'ortodontiya', 'terapevtychna-stomatologiya', 'protezuvannya',
             'estetychna-stomatologiya', 'dytyacha-stomatologiya', 'gnatologiya', 'parodontologiya']
GAL_TITLES = {'komanda': 'Команда і обладнання', 'implantaciya': 'Імплантація', 'endodontiya': 'Ендодонтія',
              'ortodontiya': 'Ортодонтія', 'terapevtychna-stomatologiya': 'Терапія', 'protezuvannya': 'Протезування',
              'estetychna-stomatologiya': 'Естетика', 'dytyacha-stomatologiya': 'Дитяча', 'gnatologiya': 'Гнатологія',
              'parodontologiya': 'Пародонтологія'}
LIMIT = 14
gallery = []
for cat in GAL_ORDER:
    ims = gallery_raw[cat]['images'][:LIMIT]
    gallery.append({'id': cat, 'title': GAL_TITLES[cat],
                    'images': [img(p, 'gallery', f'{cat}-{i + 1:02d}') for i, p in enumerate(ims)]})

# ------------------------------------------------------------- hero / misc
hero = [img(f'/sites/default/files/2025-07/slide2-{i}.jpg', 'hero', f'slide-{i}') for i in range(1, 7)]
hero += [img('/sites/default/files/2025-08/slide10_3.jpg', 'hero', 'slide-7'),
         img('/sites/default/files/2023-03/slide6.jpg', 'hero', 'slide-8'),
         img('/sites/default/files/2023-03/slide5.jpg', 'hero', 'slide-9'),
         img('/sites/default/files/2023-03/slide4.jpg', 'hero', 'slide-10')]

def dump(name, obj):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)

dump('services.json', services)
dump('doctors.json', doctors)
dump('assistants.json', assistants)
dump('cases.json', cases)
dump('gallery.json', gallery)
dump('hero.json', hero)
with open(os.path.join(ROOT, 'tools', 'images.manifest.json'), 'w', encoding='utf-8') as f:
    json.dump(images, f, ensure_ascii=False, indent=1)
print('services', len(services), 'doctors', len(doctors), 'assistants', len(assistants), 'images', len(images))
