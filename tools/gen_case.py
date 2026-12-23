# Генератор страниц кейсов clue: шапка, меню, футер и окно заявки берутся с главной,
# блоки кейса собираются из данных. Пишет proekty/<slug>/index.html
import os, sys, json, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_service import HEADER, MNAV, FOOTER, MODAL, CTA, rebase, esc, OUT

U = '<svg class="mark__u" viewBox="0 0 300 24" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M4 15C80 7 190 5 296 10"/><path pathLength="1" d="M40 21c80-5 160-6 240-3"/></svg>'

from devices import phone, tablet, laptop, browser

def pages_gallery(d, image_dir):
    if d.get('scroll_previews'):
        items = ''.join(
            f'<div class="cs-pages__screen" tabindex="0" role="region" aria-label="{html.escape(label, quote=True)}">'
            f'<img src="{image_dir}{esc(file)}.webp" alt="{html.escape(label, quote=True)}" loading="lazy"></div>'
            for file, label in d['pages_previews']
        )
        return f'<div class="cs-pages__im cs-pages__im--scroll" tabindex="0" role="region" aria-label="Скриншоты страниц">{items}</div>'
    if d.get('pages_previews'):
        items = ''.join(
            f'<img src="{image_dir}{esc(file)}.webp" alt="" loading="lazy">'
            for file, _ in d['pages_previews']
        )
        return f'<div class="cs-pages__im" aria-hidden="true">{items}</div>'
    return (f'<div class="cs-pages__im" aria-hidden="true">'
            f'<img src="{image_dir}p-home.webp" alt="" loading="lazy" data-par="-0.05">'
            f'<img src="{image_dir}p-model.webp" alt="" loading="lazy" data-par="0.04">'
            f'<img src="{image_dir}p-drive.webp" alt="" loading="lazy" data-par="-0.09"></div>')

def stages(items, start):
    return ''.join(f'<li data-rv><div class="cs-st__h"><h3>{esc(t)}</h3><span>( {start+i:02d} )</span></div><p>{esc(p)}</p></li>' for i,(t,p) in enumerate(items))

OTHERS = [
    ("gosmed", "#EFEEF7", "Клиника СПбГУ", "Сайт Клиники им. Н. И. Пирогова СПбГУ с направлениями, разделом для пациентов и прейскурантом.", "сайт компании"),
    ("cmclinic", "#EFF5F3", "Столичная клиника", "Сайт клиники с поиском по прайсу и записью на приём.", "сайт компании"),
    ("medcentrservis", "#F8EAF6", "Медцентрсервис", "Сайт сети клиник с каталогом услуг, выбором филиала и онлайн-записью.", "сайт компании"),
    ('sotem', '#FFE7DD', 'Сотем', 'Редизайн сайта инженерной компании. Измерительное оборудование, услуги лаборатории и консультация специалиста.', 'редизайн'),
    ('soueast', '#ECE8F3', 'SOUEAST', 'Сайт автодилера: каталог S06, S07 и S09, кредитный калькулятор и trade-in.', 'сайт компании'),
    ('avtodiler', '#DCE6F7', 'Автодилер', 'Премиальный сайт официального дилера: каталог с ценами, подбор по кузову и калькулятор кредита.', 'сайт компании'),
    ('plyn', '#E3E7D6', 'Плынь', 'Сайт студии йоги в Минске: название и логотип, абонементы, аренда залов и сертификаты.', 'сайт компании'),
    ('stroy', '#E6EAF1', 'Строй', 'Редизайн сайта девелопера: новый логотип, поиск на первом экране и каталог проектов с фильтрами.', 'редизайн'),
    ('mira', '#E3F2F1', 'MIRA', 'Редизайн сайта клиники эстетики: поиск процедур на первом экране, сравнение хит-процедур и понятный прайс.', 'редизайн'),
    ('elamby', '#DDE3FE', 'Elamby', 'Интернет-магазин уличной одежды: название и логотип, флагманская модель на первом экране, готовые образы и карточка товара.', 'интернет-магазин'),
    ('qonto', '#F0F0F0', 'Qonto', 'Сайт финансового сервиса для бизнеса: бизнес-счёт, карты и инструменты управления финансами.', 'сайт компании'),
    ('belgee', '#DDEEF7', 'Belgee', 'Рекламный сайт автодилера: каталог, страница X70, кредитный калькулятор и трейд-ин.', 'рекламный сайт'),
    ('zionpayment', '#DDF3E8', 'Zionpayment', 'Сайт сервиса криптоэквайринга: живые макеты чекаута и кабинета, страница для разработчиков с примерами кода.', 'сайт компании'),
]

# Акцент бренда для градиента карточки проекта (светлый фон из OTHERS → насыщенный оттенок бренда)
ACCENT = {"gosmed": "#777BC0", "cmclinic": "#EA003D", "medcentrservis": "#FA0861", 'sotem': '#FF5108', 'soueast': '#293AFF', 'belgee': '#428BB7', 'qonto': '#777777', 'avtodiler': '#3B7BE8', 'plyn': '#A9B98A', 'stroy': '#F2604C', 'mira': '#1FA8A4', 'elamby': '#284BFA', 'zionpayment': '#32DB9A'}

def industry(d):
    """Ссылка с кейса на отраслевую страницу (поле "industry" в json: адрес, заголовок, текст, кнопка)."""
    if not d.get('industry'):
        return ''
    href, t, p, btn = d['industry']
    return f'''
<!-- 11 ОТРАСЛЕВАЯ СТРАНИЦА -->
<section class="card go" aria-labelledby="ind-t">
  <div class="cs-blue__bg" aria-hidden="true" style="background-image:url(assets/img/deco/waves-white.svg)"></div>
  <div class="go__tx">
    <p class="aside aside--on-b">( для вашего бизнеса )</p>
    <h2 class="go__t" id="ind-t" data-rv>{esc(t)}</h2>
    <p class="go__p">{esc(p)}</p>
  </div>
  <div class="go__act">
    <a class="btn btn--light btn--lg" href="{href}">{esc(btn)} <span class="btn__ar" aria-hidden="true">→</span></a>
  </div>
</section>
'''

def site_link(d):
    """Ссылка на живой сайт (поле "site" в json: адрес, подпись). Только для реальных проектов."""
    if not d.get('site'):
        return ''
    href, label = d['site']
    return (f'<p class="aside cs-about__lb2">( сайт )</p>'
            f'<a class="btn btn--dark" style="margin-top:14px" href="{esc(href)}" target="_blank" rel="noopener">{esc(label)} <span class="btn__ar" aria-hidden="true">↗</span></a>')

def targets(d):
    if not d.get('targets'):
        return ''
    t = d['targets']
    items = ''.join(f'<div class="cs-targets__item"><strong>{esc(value)}</strong><span>{esc(label)}</span></div>' for value, label in t['items'])
    return (f'<section class="card cs-targets" aria-label="{esc(t["title"])}">'
            f'<h2>{esc(t["title"])}</h2><div class="cs-targets__grid">{items}</div>'
            f'<p>{esc(t["note"])}</p></section>')

def ink(c):
    """Цвет текста на плашке цвета c."""
    r, g, b = (int(c[i:i+2], 16) for i in (1, 3, 5))
    return '#14161c' if r*.299 + g*.587 + b*.114 > 150 else '#fff'

def more_projects(cur):
    cards = ''
    medical = ('medcentrservis', 'cmclinic', 'gosmed')
    others = [o for o in OTHERS if o[0] != cur]
    others.sort(key=lambda project: (project[0] in medical) != (cur in medical))
    for n, (slug, bg, name, text, tag) in enumerate(others[:3]):
        cards += (f'<a class="wk__i" href="proekty/{slug}/" data-rv><div class="wk__im wk__im--g" style="--pb:{bg};--pa:{ACCENT.get(slug, bg)}">'
                  f'<div class="laptop laptop--sm" data-par="-0.05"><div class="laptop__scr"><img src="assets/img/concepts/{slug}.webp" alt="{name} — первый экран" width="1200" height="760" loading="lazy"></div><div class="laptop__base"></div></div>'
                  f'<span class="wk__cur" aria-hidden="true">смотреть<br>кейс</span></div>'
                  f'<div class="wk__tx"><span class="wk__n">( {n+1:02d} )</span><h3>{name}</h3><span class="wk__tg">{tag}</span><p>{esc(text)}</p></div></a>')
    return f'''
<!-- 12 ЕЩЁ ПРОЕКТЫ -->
<section aria-labelledby="more-t">
  <div class="sec"><p class="aside">( ещё проекты )</p><h2 class="sec__t" id="more-t" data-rv>Другие <span class="mark c-b">проекты{U}</span></h2></div>
  <div class="cs-more">{cards}</div>
</section>
'''

def page(d):
    case_attr = ' data-case="belgee"' if d['slug'] == 'belgee' else ''
    I = f"assets/img/cases/{d['slug']}/"
    cur = HEADER  # «проекты» в меню
    cur = cur.replace('<a class="pill" href="proekty/">проекты</a>', '<a class="pill" href="proekty/" aria-current="page">проекты</a>')
    fonts = ''.join(f'<div class="sg-type__row"><span class="sg-type__k">{k}</span><span class="sg-type__s" style="font-size:min({fs}px,64px,12vw);font-weight:{fw}">{esc(t)}</span><span class="sg-type__m">{m}</span></div>' for k,fs,fw,t,m in d['type'])
    colors = ''.join(f'<div class="sg-col"><span style="background:{c}"></span><b>{n}</b><small>{c}</small></div>' for n,c in d['colors'])
    stack = ''.join(f'<li>{esc(s)}</li>' for s in d['stack'])
    A = lambda k, v: esc(d.get('alts', {}).get(k, v))   # подписи картинок можно переопределить в данных кейса
    b1, b2, b3 = d.get('buttons', ['Записаться →', 'Узнать о модели', 'Выходные'])
    grid = ''.join(f'<div><b>{w}</b><span style="--n:{n}"></span></div>' for w, n in d.get('grid', [[1440, 12], [768, 8], [390, 4]]))
    main, second, text = (c for _, c in d['colors'][:3])   # главный, второй, цвет текста
    sg_vars = f'--m:{main};--mi:{ink(main)};--s:{second};--si:{ink(second)};--t:{text}'
    body = f'''<!-- 01 ПЕРВЫЙ ЭКРАН КЕЙСА -->
<section class="card cs-hero" aria-labelledby="cs-t">
  <div class="cs-hero__bg" aria-hidden="true" style="background-image:url({I}waves-blue.svg)"></div>
  <nav class="crumbs cs-hero__crumbs" aria-label="Хлебные крошки"><a href="./">главная</a><span aria-hidden="true">/</span><a href="proekty/">проекты</a><span aria-hidden="true">/</span><span aria-current="page">{esc(d['name'])}</span></nav>
  <p class="cs-hero__cap">{esc(d['caption'])}</p>
  <h1 class="cs-hero__t" id="cs-t" style="--k:{min(1, 6.2/len(d['title'])):.3f}"><span>{esc(d['title'])}</span></h1>
  <div class="cs-hero__ph" data-par="-0.12">{phone(I+'m-hero.webp', d['name']+' — мобильная версия, первый экран')}</div>
</section>

<!-- 02 О ПРОЕКТЕ -->
<section class="card cs-about" aria-label="О проекте">
  <div class="cs-about__l">
    <p class="aside">( о проекте )</p>
    <h2 class="cs-about__t" data-rv>{esc(d['about_title'])}</h2>
    <p class="cs-about__p">{esc(d['about_text'])}</p>
  </div>
  <div class="cs-about__r">
    <p class="aside">( задача )</p>
    <p class="cs-about__task">{esc(d['task'])}</p>
    <p class="aside cs-about__lb2">( стек работ )</p>
    <ul class="cs-about__stack">{stack}</ul>
{'    ' + site_link(d) if d.get('site') else ''}
  </div>
</section>

<!-- 03 БОЛЬШАЯ КАРТОЧКА С НАЗВАНИЕМ -->
<section class="card cs-name" aria-hidden="true">
  <div class="cs-name__ph" data-par="0.08" style="background-image:url({I}photo.webp)"></div>
  <p class="cs-name__t" style="--k:{min(1, 6.2/len(d['name'])):.3f}">{esc(d['name'])}</p>
</section>

<!-- 04 ЭКРАНЫ: КОМПЬЮТЕР И ТЕЛЕФОН -->
<div class="cs-two">
  <div class="card cs-two__i cs-two__i--blue" data-rv><div class="cs-two__lap" data-par="-0.05">{laptop(I+'d-hero.webp', 'Первый экран на компьютере')}</div></div>
  <div class="card cs-two__i cs-two__i--warm" data-rv><div class="cs-two__ph" data-par="-0.1">{phone(I+'m-color.webp', A('m-color','Выбор цвета на телефоне'), 'dv-ph--tilt')}</div></div>
</div>

<!-- 05 ЭТАПЫ 01–03 -->
<section class="card cs-st" aria-label="Этапы работы">
  <div class="cs-st__tx"><p class="aside">( этапы работы )</p><ol class="cs-st__list">{stages(d['stages1'],1)}</ol></div>
  <div class="cs-st__im"><div class="cs-st__tb" data-par="-0.05">{tablet(I+'t-hero.webp',d.get('alt_tablet','Версия для планшета'))}</div><div class="cs-st__ph" data-par="-0.14">{phone(I+'m-hero.webp','Версия для телефона')}</div></div>
</section>

<!-- 06 СТИЛЬ: ШРИФТЫ, ЦВЕТА, КНОПКИ -->
<div class="cs-two cs-sg" style="{sg_vars}">
  <div class="card cs-two__i cs-two__i--warm cs-two__i--sg" data-rv>
    <div class="sg">
      <p class="sg__h">Шрифт</p>
      <p class="sg__font">{esc(d['font'])}</p>
      <div class="spec" aria-hidden="true"><span class="spec__aa">Аа</span><span class="spec__abc">АБВГДЕЖЗИКЛМНОП<br>РСТУФХЦЧШЩЭЮЯ<br>0123456789</span></div>
      <div class="sg-type">{fonts}</div>
    </div>
  </div>
  <div class="card cs-two__i cs-two__i--cool cs-two__i--sg" data-rv>
    <div class="sg">
      <p class="sg__h">Цвета</p>
      <div class="sg-cols">{colors}</div>
      <p class="sg__h sg__h--2">Кнопки</p>
      <div class="sg-btns"><span class="sg-b sg-b--w">{esc(b1)}</span><span class="sg-b sg-b--o">{esc(b2)}</span><span class="sg-b sg-b--chip">{esc(b3)}</span></div>
      <p class="sg__h sg__h--2">Сетка</p>
      <div class="sg-grid">{grid}</div>
    </div>
  </div>
</div>

<!-- 07 ЭТАПЫ 04–06 -->
<section class="card cs-st cs-st--rev" aria-label="Этапы работы, продолжение">
  <div class="cs-st__im cs-st__im--phones"><div class="cs-st__bg" aria-hidden="true" style="background-image:url({I}waves-blue.svg)"></div><div data-par="-0.06">{phone(I+'m-form.webp',A('m-form','Форма записи на тест-драйв'))}</div><div data-par="-0.16">{phone(I+'m-done.webp',A('m-done','Экран после записи'))}</div></div>
  <div class="cs-st__tx"><p class="aside">( этапы работы )</p><ol class="cs-st__list">{stages(d['stages2'],4)}</ol></div>
</section>

<!-- 08 СИНЯЯ КАРТОЧКА С ФОРМОЙ -->
<section class="card cs-blue" aria-label="{A('blue','Форма записи')}">
  <div class="cs-blue__bg" aria-hidden="true" style="background-image:url({I}waves-white.svg)"></div>
  <div class="cs-blue__ph" data-par="-0.1">{phone(I+'m-form.webp',A('m-form2','Форма записи на тест-драйв на телефоне'))}</div>
</section>

<!-- 09 ОСНОВНЫЕ СТРАНИЦЫ -->
<section class="card cs-pages{' cs-pages--gallery' if d.get('pages_previews') else ''}" aria-labelledby="pg-t">
  <div class="cs-pages__tx">
    <p class="aside">( о сайте )</p>
    <h2 class="cs-pages__t" id="pg-t" data-rv>Основные страницы</h2>
    {''.join(f'<p class="cs-pages__p">{esc(p)}</p>' for p in d['pages_text'])}
  </div>
  {pages_gallery(d, I)}
</section>

{targets(d)}<!-- 10 БРАУЗЕР -->
<section class="card cs-br" aria-label="{A('br','Раздел технологий в браузере')}">
  <div class="cs-br__bg" aria-hidden="true" style="background-image:url({I}waves-blue.svg)"></div>
  <div class="cs-br__w" data-par="-0.06">{browser(I+'d-specs.webp',A('d-specs','Раздел «Технологии» на компьютере'))}</div>
</section>

<!-- 11 ВСЕ ЭКРАНЫ НА ТЕЛЕФОНЕ -->
<section class="card cs-row" aria-labelledby="row-t">
  <div class="cs-row__tx"><p class="aside">( мобильная версия )</p><h2 class="cs-row__t" id="row-t" data-rv>{esc(d['mobile_title'])}</h2><p class="cs-row__p">{esc(d['mobile_text'])}</p></div>
  <div class="cs-row__phs">{''.join(f'<div data-par="{p}">{phone(I+n+".webp","")}</div>' for n,p in [('m-hero','-0.04'),('m-color','-0.1'),('m-form','-0.04'),('m-done','-0.1')])}</div>
</section>

'''
    th = dict(d.get('theme') or {})   # тема кейса в цветах проекта: accent, bg, card, tint; mode: dark (по умолчанию) или brand
    mode = th.pop('mode', 'dark')
    th_cls = (' cs-th cs-dark' if mode == 'dark' else ' cs-th') if th else ''
    th_sty = (' style="' + ';'.join(f'--c{k[0]}:{v}' for k, v in th.items()) + '"') if th else ''
    head = f'''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(d.get('seo_title') or d['name'] + ' — кейс clue')}</title>
<meta name="description" content="{esc(d['meta'])}">
<meta property="og:title" content="{esc(d.get('seo_title') or d['name'] + ' — кейс clue')}">
<meta property="og:description" content="{esc(d['meta'])}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#F2F2F2">
<link rel="icon" type="image/svg+xml" href="assets/img/logo/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="assets/img/logo/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="assets/img/logo/favicon-192.png">
<link rel="apple-touch-icon" href="assets/img/logo/apple-touch-icon.png">
<link rel="preload" href="assets/fonts/InterDisplay-Regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="assets/css/style.css">
<script>document.documentElement.classList.add('js');setTimeout(function(){{document.documentElement.classList.add('ft-done')}},2500)</script>
</head>
<body class="page-case{th_cls}"{case_attr}{th_sty}>
<a class="skip" href="#main">Перейти к содержанию</a>

'''
    out = head + cur + MNAV + '<main id="main">\n\n' + body + industry(d) + more_projects(d['slug']) + CTA + '</main>\n\n' + FOOTER + MODAL + '<script src="assets/js/main.js" defer></script>\n</body>\n</html>\n'
    return rebase(out, 2, 'proekty')

if __name__ == '__main__':
    data = json.load(open(sys.argv[1], encoding='utf-8'))
    for d in data:
        p = os.path.join(OUT, 'proekty', d['slug'], 'index.html')
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'w', encoding='utf-8').write(page(d))
        print('ok', p)
