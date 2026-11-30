# -*- coding: utf-8 -*-
import re, json, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from articles import ARTICLES
os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))
TPL = open('sayt-ili-telegram-bot.html', encoding='utf-8').read()
MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
def ru_date(iso):
    y, m, d = iso.split('-'); return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y)
EXTRA_CSS = ('<style>.art h3{font-size:19px;letter-spacing:-.01em;margin:30px 0 10px;font-weight:600;color:#fff}'
             '.art ol{padding-left:22px;margin:0 0 16px}.art ol li{color:#c9c9c9;font-size:16.5px;line-height:1.7;margin:0 0 10px;padding-left:4px}'
             '.art table.mkt{margin:8px 0 24px}.art .mt td{white-space:normal!important;font-family:inherit!important;font-size:15px!important;text-align:left!important;color:#c9c9c9!important;line-height:1.55}.art .mt td:first-child{color:#fff!important}.art .mt th:last-child{text-align:left}.art b{color:#fff;font-weight:600}'
             '.stl{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px;margin-top:26px}'
             '.stl a{display:block;border:1px solid var(--line);border-radius:16px;padding:20px 22px;background:var(--card);transition:.22s}'
             '.stl a:hover{border-color:#fff}.stl b{display:block;font-size:17px;line-height:1.35;letter-spacing:-.01em;margin-bottom:8px;color:#fff}'
             '.stl span{display:block;font-size:14px;line-height:1.55;color:var(--dim)}'
             '.sth{font-size:clamp(22px,3vw,30px);letter-spacing:-.03em;margin:56px 0 0;font-weight:700}</style>')

def esc(t):
    return html.escape(t, quote=True)

# ---------- existing articles (for lists) ----------
OLD = ['skolko-stoit-sayt', 'skolko-stoit-lending', 'skolko-stoit-sayt-vizitka', 'skolko-stoit-korporativnyy-sayt', 'skolko-stoit-internet-magazin',
       'skolko-stoit-sayt-katalog', 'skolko-stoit-sayt-na-tilde', 'skolko-stoit-sayt-na-wordpress', 'skolko-stoit-dizayn-sayta', 'skolko-stoit-redizayn-sayta',
       'skolko-stoit-kviz', 'skolko-stoit-domen-i-hosting', 'skolko-stoit-podderzhka-sayta', 'skolko-stoit-telegram-bot', 'skolko-stoit-chat-bot',
       'skolko-stoit-ii-konsultant', 'skolko-stoit-telegram-mini-app', 'skolko-stoit-prezentaciya', 'skolko-stoit-pitch-deck',
       'chto-vhodit-v-sozdanie-sayta', 'lending-ili-sayt', 'tilda-ili-wordpress', 'sayt-ili-telegram-bot', 'sayt-ili-avito', 'frilanser-ili-studiya',
       'neyroset-dlya-sozdaniya-sayta', 'neyroset-dlya-prezentacii']
def meta(slug):
    s = open(slug + '.html', encoding='utf-8').read()
    h1 = re.sub(r'<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1)).strip()
    d = re.search(r'<meta name="description" content="([^"]*)"', s).group(1)
    return h1, html.unescape(d)
OLDM = {sl: meta(sl) for sl in OLD}
NEWM = {a['slug']: (a['h1'], a['desc']) for a in ARTICLES}

def short_desc(d, n=140):
    if len(d) <= n: return d
    cut = d[:n].rsplit(' ', 1)[0].rstrip(',.:;—')
    return cut + '…'

# artnav (pills) for article pages: guides first, then old
def artnav(exclude):
    links = [(sl, NEWM[sl][0]) for sl in NEWM] + [(sl, OLDM[sl][0]) for sl in OLD]
    return ''.join('<a href="/%s.html">%s</a>' % (sl, esc(t)) for sl, t in links if sl != exclude)

def head_for(title, desc, url, ld_list, og_type='article'):
    s = TPL
    a = s.find('<title>'); b = s.find('<script>window.okC')
    head = s[a:b]
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(title), head)
    head = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + esc(desc), head)
    head = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url, head)
    head = re.sub(r'(<meta property="og:type" content=")[^"]*', lambda m: m.group(1) + og_type, head)
    head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + esc(title), head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + esc(desc), head)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    head = head.replace('</style>', '</style>' + EXTRA_CSS, 1) if False else head
    lds = ''.join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in ld_list)
    return s[:a] + head + EXTRA_CSS + lds + s[b:s.find('<main id="top">')]

def tail_from_brief(exclude):
    s = TPL
    t = s[s.find('<section id="brief">'):]
    t = t.replace('<summary>Другие разборы цен</summary>', '<summary>Другие статьи</summary>')
    t = re.sub(r'<div class="artnav">.*?</div>', lambda m: '<div class="artnav">' + artnav(exclude) + '</div>', t, count=1, flags=re.S)
    return t

AUTHOR = {"@type": "Person", "name": "Софья Хрипунова", "jobTitle": "Разработчик сайтов и Telegram-ботов", "url": "https://ysddev.com/#about",
          "worksFor": {"@type": "Organization", "name": "YSD DEV", "url": "https://ysddev.com/"},
          "sameAs": ["https://profi.ru/profile/KhripunovaSM/", "https://profi.ru/profile/SherzodaYN/"]}
PUB = {"@type": "ProfessionalService", "name": "YSD DEV", "url": "https://ysddev.com/", "email": "hello@ysddev.com", "image": "https://ysddev.com/og.png",
       "telephone": "+7 909 098-27-37", "sameAs": ["https://t.me/ysddev", "https://profi.ru/profile/KhripunovaSM/", "https://profi.ru/profile/SherzodaYN/"]}
ARROW = re.search(r'<a class="btn" href="#brief">(<svg.*?</svg>)<span>Оценить мою задачу</span>', TPL, re.S).group(1)

for a in ARTICLES:
    DATE_ISO = a.get('date', '2026-12-01'); DATE_RU = ru_date(DATE_ISO)
    url = 'https://ysddev.com/%s.html' % a['slug']
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": a['h1'], "description": a['desc'], "url": url, "inLanguage": "ru-RU",
         "datePublished": DATE_ISO, "dateModified": DATE_ISO, "mainEntityOfPage": {"@type": "WebPage", "@id": url}, "author": AUTHOR, "publisher": PUB,
         "image": "https://ysddev.com/og.png"},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "YSD DEV", "item": "https://ysddev.com/"},
            {"@type": "ListItem", "position": 2, "name": "Статьи", "item": "https://ysddev.com/stati.html"},
            {"@type": "ListItem", "position": 3, "name": a['h1'], "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a['faq']]},
    ]
    cta_href, cta_txt = a['cta']
    main = ('<main id="top"><section class="hero svc"><div class="wrap"><nav class="crumbs" aria-label="Хлебные крошки"><a href="/">YSD DEV</a><span>/</span>'
            '<a href="/stati.html">Статьи</a></nav><h1>%s</h1><p class="lead">%s</p>'
            '<p class="byline">Автор — <a href="/#about">Софья Хрипунова</a>, разработчик YSD DEV · отзывы клиентов на '
            '<a href="https://profi.ru/profile/KhripunovaSM/" target="_blank" rel="noopener">Профи.ру</a> · <time datetime="%s">%s</time></p>'
            '<div class="ansbox"><b>Коротко</b><p>%s</p></div>'
            '<div class="cta" style="margin-top:34px"><a class="btn" href="#brief">%s<span>Оценить мою задачу</span></a>'
            '<a class="btn ghost" href="%s">%s</a></div></div></section>'
            '<section id="text"><div class="wrap"><div class="art r">%s</div>'
            '<div class="gonext r"><p>Хотите, чтобы это сделали за вас? Опишите задачу — назовём состав, цену и срок. Оценка бесплатная.</p>'
            '<a class="btn" href="#brief">%s<span>Оставить заявку</span></a></div></div></section>'
            '<section id="faq"><div class="wrap"><p class="eyebrow r">Частые вопросы</p><h2 class="r">Что спрашивают<br>чаще всего</h2><div class="qas r">%s</div></div></section>'
            ) % (esc(a['h1']), a['lead'], DATE_ISO, DATE_RU, a['short'], ARROW, cta_href, cta_txt, a['body'], ARROW,
                 ''.join('<details class="qa"><summary>%s</summary><p>%s</p></details>' % (esc(q), esc(ans)) for q, ans in a['faq']))
    page = head_for(a['title'], a['desc'], url, ld) + main + tail_from_brief(a['slug'])
    open(a['slug'] + '.html', 'w', encoding='utf-8').write(page)

# ---------- artnav on all article pages ----------
import glob
for f in glob.glob('*.html'):
    t = open(f, encoding='utf-8').read()
    if '<div class="artnav">' not in t: continue
    n = re.sub(r'<div class="artnav">.*?</div>', lambda m: '<div class="artnav">' + artnav(f[:-5]) + '</div>', t, count=1, flags=re.S)
    if n != t: open(f, 'w', encoding='utf-8').write(n)

# ---------- sitemap ----------
sm = open('sitemap.xml', encoding='utf-8').read()
for sl in ['stati'] + [a['slug'] for a in ARTICLES]:
    u = 'https://ysddev.com/%s.html' % sl
    if u not in sm:
        sm = sm.replace('</urlset>', '<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n</urlset>' % (u, ARTICLES[-1].get('date', '2026-12-01')))
open('sitemap.xml', 'w', encoding='utf-8').write(sm)

# ---------- stati.html (index) ----------
GROUPS = [
    ('Как сделать', [a['slug'] for a in ARTICLES]),
    ('Что выбрать', ['lending-ili-sayt', 'tilda-ili-wordpress', 'sayt-ili-telegram-bot', 'sayt-ili-avito', 'frilanser-ili-studiya',
                     'chto-vhodit-v-sozdanie-sayta', 'neyroset-dlya-sozdaniya-sayta', 'neyroset-dlya-prezentacii']),
    ('Сколько стоит', [s for s in OLD if s.startswith('skolko-stoit')]),
]
ALLM = dict(OLDM); ALLM.update(NEWM)
url = 'https://ysddev.com/stati.html'
items = []
body = ''
for g, sl in GROUPS:
    body += '<h2 class="sth r">%s</h2><div class="stl r">' % g
    for x in sl:
        h1, d = ALLM[x]
        body += '<a href="/%s.html"><b>%s</b><span>%s</span></a>' % (x, esc(h1), esc(short_desc(d)))
        items.append(x)
    body += '</div>'
ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Статьи YSD DEV", "url": url, "inLanguage": "ru-RU",
       "description": "Статьи о сайтах, ботах и рекламе: как сделать, что выбрать и сколько стоит.",
       "hasPart": [{"@type": "Article", "headline": ALLM[x][0], "url": "https://ysddev.com/%s.html" % x} for x in items]},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "YSD DEV", "item": "https://ysddev.com/"},
          {"@type": "ListItem", "position": 2, "name": "Статьи", "item": url}]}]
main = ('<main id="top"><section class="hero svc"><div class="wrap"><nav class="crumbs" aria-label="Хлебные крошки"><a href="/">YSD DEV</a><span>/</span><span>Статьи</span></nav>'
        '<h1>Статьи о сайтах, ботах и рекламе</h1><p class="lead">Как сделать сайт и бота, как продвигать и обслуживать, что выбрать и сколько это стоит. '
        'Пишем по своему опыту и своим ценам.</p></div></section><section id="text"><div class="wrap">%s</div></section>') % body
page = head_for('Статьи о сайтах, Telegram-ботах и рекламе · YSD DEV',
                'Статьи YSD DEV: как создать и продвигать сайт, как настроить Яндекс Директ, как обслуживать сайт, что выбрать и сколько стоит сайт, бот и презентация.',
                url, ld, og_type='website') + main + tail_from_brief('')
page = re.sub(r'<details class="more-links r">.*?</details>', '', page, count=1, flags=re.S)
open('stati.html', 'w', encoding='utf-8').write(page)
print('articles', len(ARTICLES), 'index items', len(items))

# ---------- блок «Студия YSD DEV» во всех статьях ----------
PROMO_CSS = ('<style id="ysdp-css">.ysdpro{padding-top:0}.ysdp{border:1px solid var(--line);background:var(--card);border-radius:20px;padding:34px 32px;max-width:980px}'
             '.ysdp-k{font-family:var(--m);font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--dim);margin:0 0 12px}'
             '.ysdp h2{font-size:clamp(24px,3.4vw,36px);letter-spacing:-.03em;line-height:1.15;margin:0 0 14px;font-weight:700}'
             '.ysdp>p{color:#c9c9c9;font-size:16.5px;line-height:1.7;margin:0 0 22px;max-width:70ch}'
             '.ysdp-l{list-style:none;padding:0;margin:0 0 26px;display:grid;grid-template-columns:repeat(4,1fr);gap:10px}'
             '.ysdp-l li{border:1px solid var(--line);border-radius:14px;padding:16px;color:var(--dim);font-size:14px;line-height:1.45}'
             '.ysdp-l b{display:block;color:#fff;font-size:22px;letter-spacing:-.02em;margin-bottom:4px}'
             '.ysdp .cta{display:flex;flex-wrap:wrap;gap:10px;margin:0}'
             '@media (max-width:860px){.ysdp-l{grid-template-columns:repeat(2,1fr)}.ysdp{padding:26px 20px}}</style>')
PROMO_HTML = ('<!--ysdpro--><section class="ysdpro"><div class="wrap"><div class="ysdp r">'
              '<p class="ysdp-k">Студия YSD DEV</p><h2>Сайт, бот, реклама и дизайн — в одной студии</h2>'
              '<p>Сайты и интернет-магазины, Telegram-боты и ИИ-ассистенты, Яндекс Директ, SEO, карты, Авито, дизайн и презентации — 200 услуг по единому прайсу. '
              'Один подрядчик вместо пяти: не нужно каждому заново объяснять задачу и стыковать их работу между собой. Сделаем сайт, настроим рекламу и посчитаем заявки.</p>'
              '<ul class="ysdp-l"><li><b>180+</b>работ онлайн — можно открыть и потрогать</li><li><b>60+</b>отзывов, рейтинг 5,0 на Профи.ру</li>'
              '<li><b>1–5 дней</b>на сайт, смета и срок — в первый день</li><li><b>Договор</b>оплата 50/50, 14 дней правок бесплатно</li></ul>'
              '<div class="cta"><a class="btn" href="#brief">Обсудить задачу</a><a class="btn ghost" href="/#works">Посмотреть работы</a>'
              '<a class="btn ghost" href="/#prices">Все 200 услуг и цены</a></div></div></div></section><!--/ysdpro-->')
for sl in [a['slug'] for a in ARTICLES] + OLD:
    f = sl + '.html'; t = open(f, encoding='utf-8').read(); o = t
    t = re.sub(r'<!--ysdpro-->.*?<!--/ysdpro-->', '', t, flags=re.S)
    t = re.sub(r'<style id="ysdp-css">.*?</style>', '', t, flags=re.S)
    t = t.replace('</head>', PROMO_CSS + '</head>', 1)
    k = t.find('<section id="faq">')
    if k < 0: k = t.find('<section id="brief">')
    t = t[:k] + PROMO_HTML + t[k:]
    if t != o: open(f, 'w', encoding='utf-8').write(t)
print('promo on', len(ARTICLES) + len(OLD), 'pages')
