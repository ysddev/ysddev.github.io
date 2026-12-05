# -*- coding: utf-8 -*-
import re, json, os, sys, html
sys.path.insert(0, os.path.dirname(__file__))
from articles import ARTICLES, NEW_SLUGS
os.chdir(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')))
TPL = open('sayt-ili-telegram-bot.html', encoding='utf-8').read()
MONTHS = ['января','февраля','марта','апреля','мая','июня','июля','августа','сентября','октября','ноября','декабря']
def ru_date(iso):
    y, m, d = iso.split('-'); return '%d %s %s' % (int(d), MONTHS[int(m) - 1], y)
EXTRA_CSS = ('<style>.art h3{font-size:19px;letter-spacing:-.01em;margin:30px 0 10px;font-weight:600;color:#fff}'
             '.art ol{padding-left:22px;margin:0 0 16px}.art ol li{color:#c9c9c9;font-size:16.5px;line-height:1.7;margin:0 0 10px;padding-left:4px}'
             '.art table.mkt{margin:8px 0 24px}.art .mt td{white-space:normal!important;font-family:inherit!important;font-size:15px!important;text-align:left!important;color:#c9c9c9!important;line-height:1.55}.art .mt td:first-child{color:#fff!important}.art .mt th:last-child{text-align:left}.art b{color:#fff;font-weight:600}'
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

# ---------- рубрики ----------
CATS = [  # key, заголовок рубрики, короткая метка, цвет (r,g,b)
    ('sites',  'Сайты',                  'Сайты',        '125,168,255'),
    ('promo',  'Продвижение и реклама',  'Продвижение',  '95,221,178'),
    ('apps',   'Боты, ИИ и приложения',  'Боты и ИИ',    '179,157,255'),
    ('design', 'Дизайн и презентации',   'Дизайн',       '255,143,177'),
    ('choose', 'Что выбрать',            'Что выбрать',  '255,196,107'),
    ('price',  'Сколько стоит',          'Цены',         '214,214,226'),
]
CATD = {k: (t, s, c) for k, t, s, c in CATS}
CATMAP = {
    'kak-sozdat-sayt': 'sites', 'kak-obsluzhivat-sayt': 'sites', 'gde-sozdat-sayt-besplatno': 'sites', 'kak-sozdat-internet-magazin': 'sites',
    'pochemu-sayt-ne-prinosit-zayavki': 'promo', 'kak-prodvigat-sayt': 'promo', 'kak-nastroit-yandex-direct': 'promo',
    'kak-prodvigat-obyavleniya-na-avito': 'promo', 'kak-dobavit-sayt-v-yandeks': 'promo',
    'kak-sozdat-telegram-bota': 'apps', 'kak-sozdat-chat-bota': 'apps',
    'kak-sdelat-prezentaciyu': 'design', 'kak-sdelat-logotip': 'design',
    'lending-ili-sayt': 'choose', 'tilda-ili-wordpress': 'choose', 'sayt-ili-telegram-bot': 'choose', 'sayt-ili-avito': 'choose',
    'frilanser-ili-studiya': 'choose', 'chto-vhodit-v-sozdanie-sayta': 'choose', 'neyroset-dlya-sozdaniya-sayta': 'choose',
    'neyroset-dlya-prezentacii': 'choose',
}
for _a in ARTICLES:
    if _a.get('cat'): CATMAP[_a['slug']] = 'apps' if _a['cat'] == 'bots' else _a['cat']
for _s in list(NEWM) + OLD:
    if _s.startswith('skolko-stoit'): CATMAP[_s] = 'price'
    CATMAP.setdefault(_s, 'sites')
ALLSLUGS = list(NEWM) + OLD
ARTD = {a['slug']: a for a in ARTICLES}

def read_min(slug):
    if slug in ARTD:
        a = ARTD[slug]; txt = a['short'] + ' ' + a['body'] + ' '.join(q + ' ' + x for q, x in a['faq'])
    else:
        s = open(slug + '.html', encoding='utf-8').read()
        txt = s[s.find('<main'):s.find('<section id="brief">')]
    words = len(re.sub(r'<[^>]+>', ' ', txt).split())
    return max(3, round(words / 170))
RMIN = {s: read_min(s) for s in ALLSLUGS}

def card(slug, tag='a', extra=''):
    h1, d = (NEWM.get(slug) or OLDM[slug])
    k = CATMAP[slug]; t, short, c = CATD[k]
    nw = '<i class="nw">Новое</i>' if slug in NEW_SLUGS else ''
    return ('<a class="stc" href="/%s.html" data-c="%s" data-n="%d" style="--c:%s"%s><span class="stm"><em>%s</em><span>%d мин</span>%s</span>'
            '<b>%s</b><span class="std">%s</span></a>') % (slug, k, slug in NEW_SLUGS, c, extra, short, RMIN[slug], nw, esc(h1), re.sub(r'(\d) (\d{3})(?!\d)', '\\1\u00a0\\2', esc(short_desc(d, 130))))

CARD_CSS = ('.stl{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px;margin-top:24px}'
            '.stc{--c:255,255,255;position:relative;display:flex;flex-direction:column;gap:10px;border:1px solid var(--line);border-radius:18px;padding:20px 22px 22px;'
            'background:linear-gradient(180deg,rgba(var(--c),.075),rgba(var(--c),0) 62%),#0d0d10;transition:border-color .2s,transform .2s;text-decoration:none}'
            '.stc:hover{border-color:rgba(var(--c),.55);transform:translateY(-2px)}.stc:focus-visible{outline:2px solid rgb(var(--c));outline-offset:3px}'
            '.stm{display:flex;align-items:center;gap:12px;min-height:22px;font-size:12.5px;color:var(--dim);line-height:1}'
            '.stm em{font-style:normal;color:rgb(var(--c));display:inline-flex;align-items:center;gap:8px}'
            '.stm em::before{content:"";width:7px;height:7px;border-radius:50%;background:rgb(var(--c));box-shadow:0 0 0 3px rgba(var(--c),.18)}'
            '.stc .nw{margin-left:auto;font-style:normal;font-size:11.5px;font-weight:600;color:#0b0b0e;background:rgb(var(--c));border-radius:99px;padding:4px 9px}'
            '.stc b{display:block;font-size:17.5px;line-height:1.35;letter-spacing:-.01em;color:#fff;font-weight:600;margin:2px 0 0}'
            '.stc .std{display:block;font-size:14px;line-height:1.55;color:var(--dim)}'
            '@media (prefers-reduced-motion:reduce){.stc,.stc:hover{transition:none;transform:none}}')
EXTRA_CSS = EXTRA_CSS.replace('</style>', CARD_CSS + '</style>')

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
PUB = {"@type": "ProfessionalService", "name": "YSD DEV", "url": "https://ysddev.com/", "email": "ysddev@yandex.ru", "image": "https://ysddev.com/og.png",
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
def in_cat(k):
    sl = [s for s in ALLSLUGS if CATMAP[s] == k]
    return [s for s in sl if s in NEW_SLUGS] + [s for s in sl if s not in NEW_SLUGS]
ALLM = dict(OLDM); ALLM.update(NEWM)
url = 'https://ysddev.com/stati.html'
items = []
body = ''
for k, t, short, c in CATS:
    sl = in_cat(k)
    if not sl: continue
    body += '<div class="stg" id="%s" data-c="%s"><h2 class="sth r" style="--c:%s">%s<small>%d</small></h2><div class="stl">' % (k, k, c, t, len(sl))
    body += ''.join(card(x) for x in sl)
    items += sl
    body += '</div></div>'
SEARCH_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">'
              '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>')
pills = '<button type="button" data-c="all" aria-pressed="true">Все<i>%d</i></button>' % len(items)
pills += '<button type="button" data-c="new" aria-pressed="false" style="--c:255,255,255">Новые<i>%d</i></button>' % len(NEW_SLUGS)
pills += ''.join('<button type="button" data-c="%s" aria-pressed="false" style="--c:%s">%s<i>%d</i></button>' % (k, c, t, len(in_cat(k))) for k, t, s, c in CATS)
STATI_CSS = ('<style>.sf{margin-top:36px;display:flex;flex-direction:column;gap:16px}'
             '.sq{position:relative;max-width:620px}.sq svg{position:absolute;left:17px;top:50%;width:19px;height:19px;transform:translateY(-50%);color:var(--dim);pointer-events:none}'
             '.sq input{width:100%;height:54px;border-radius:15px;border:1px solid var(--line);background:#0d0d10;color:#fff;font:inherit;font-size:16px;padding:0 18px 0 48px;outline:0;transition:border-color .2s}'
             '.sq input:focus{border-color:rgba(255,255,255,.5)}.sq input::placeholder{color:#6f6f78}'
             '.sc{display:flex;flex-wrap:wrap;gap:8px}'
             '.sc button{--c:255,255,255;display:inline-flex;align-items:center;gap:9px;height:40px;padding:0 15px;border-radius:99px;border:1px solid rgba(var(--c),.26);'
             'background:linear-gradient(180deg,rgba(var(--c),.10),rgba(var(--c),.03)) #0c0c0f;color:#ececf1;font:inherit;font-size:14.5px;cursor:pointer;transition:background .2s,border-color .2s}'
             '.sc button:hover{border-color:rgba(var(--c),.6)}.sc button:focus-visible{outline:2px solid rgb(var(--c));outline-offset:2px}'
             '.sc button i{font-style:normal;font-size:12px;color:var(--dim)}'
             '.sc button[aria-pressed=true]{background:rgb(var(--c));color:#0b0b0e;border-color:transparent}.sc button[aria-pressed=true] i{color:rgba(0,0,0,.55)}'
             '.stg{scroll-margin-top:80px}.stg[hidden],.stc[hidden]{display:none!important}'
             '.sth{display:flex;align-items:baseline;gap:14px}.sth::before{content:"";align-self:center;width:10px;height:10px;border-radius:50%;background:rgb(var(--c));box-shadow:0 0 0 4px rgba(var(--c),.16)}'
             '.sth small{font-size:15px;font-weight:500;color:var(--dim);letter-spacing:0}'
             '.sempty{margin:48px 0 0;color:var(--dim);font-size:16px}.sempty a{color:#fff;text-decoration:underline;text-underline-offset:3px}'
             '#text .stg:first-child .sth{margin-top:8px}'
             '@media (max-width:640px){.sc{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:0 -16px;padding:0 16px}.sc::-webkit-scrollbar{display:none}.sc button{flex:none}}'
             '</style>')
STATI_JS = ('<script>(function(){var q=document.getElementById("sq"),bs=[].slice.call(document.querySelectorAll(".sc button")),'
            'gs=[].slice.call(document.querySelectorAll(".stg")),em=document.getElementById("sempty"),cur="all";'
            'function n(s){return s.toLowerCase().replace(/ё/g,"е")}'
            'function run(){var t=n(q.value.trim()),tot=0;gs.forEach(function(g){var c=0;[].forEach.call(g.querySelectorAll(".stc"),function(a){'
            'var ok=(cur==="all"||(cur==="new"?a.dataset.n==="1":a.dataset.c===cur))&&(!t||n(a.textContent).indexOf(t)>=0);a.hidden=!ok;if(ok)c++});'
            'g.hidden=!c;tot+=c});em.hidden=!!tot}'
            'function pick(b){cur=b.dataset.c;bs.forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});run()}'
            'bs.forEach(function(b){b.addEventListener("click",function(){pick(b)})});q.addEventListener("input",run);'
            'var h=location.hash.slice(1);bs.forEach(function(b){if(h&&b.dataset.c===h)pick(b)})})();</script>')
body = ('<div class="sf"><label class="sq">%s<input id="sq" type="search" autocomplete="off" placeholder="Найти статью: домен, Директ, бот, магазин…" aria-label="Поиск по статьям"></label>'
        '<div class="sc" role="group" aria-label="Рубрики">%s</div></div></div></section><section id="text" style="padding-top:clamp(36px,6vw,64px)"><div class="wrap">%s'
        '<p class="sempty" id="sempty" hidden>Ничего не нашли. Опишите задачу в <a href="#brief">заявке</a> — ответим и подскажем.</p></div></section>') % (SEARCH_SVG, pills, body)
ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Статьи YSD DEV", "url": url, "inLanguage": "ru-RU",
       "description": "Статьи о сайтах, ботах и рекламе: как сделать, что выбрать и сколько стоит.",
       "hasPart": [{"@type": "Article", "headline": ALLM[x][0], "url": "https://ysddev.com/%s.html" % x} for x in items]},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "YSD DEV", "item": "https://ysddev.com/"},
          {"@type": "ListItem", "position": 2, "name": "Статьи", "item": url}]}]
main = ('<main id="top"><section class="hero svc"><div class="wrap"><nav class="crumbs" aria-label="Хлебные крошки"><a href="/">YSD DEV</a><span>/</span><span>Статьи</span></nav>'
        '<h1>Статьи о сайтах, ботах и рекламе</h1><p class="lead">%d статей: как сделать сайт, бота и приложение, как продвигаться в Яндексе, на картах и во ВКонтакте, '
        'что выбрать и сколько это стоит. Пишем по своему опыту и своим ценам.</p>%s</div></section>') % (len(items), body)
page = head_for('Статьи о сайтах, Telegram-ботах, рекламе и SEO · YSD DEV',
                'Статьи YSD DEV: как создать сайт, бота и приложение, как попасть в топ Яндекса, настроить Директ, Метрику, Яндекс Карты и 2ГИС, что выбрать и сколько это стоит.',
                url, ld, og_type='website') + main + tail_from_brief('')
page = re.sub(r'<details class="more-links r">.*?</details>', '', page, count=1, flags=re.S)
page = page.replace('</head>', STATI_CSS + '</head>', 1).replace('</body>', STATI_JS + '</body>', 1)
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
REL_CSS = ('<style id="rel-css">' + CARD_CSS + '.rel{padding-top:0;border-top:0}.rel h2{font-size:clamp(22px,3vw,30px);letter-spacing:-.03em;margin:0;font-weight:700}'
           '.rel .stl{grid-template-columns:repeat(3,1fr)}@media (max-width:900px){.rel .stl{grid-template-columns:1fr}}</style>')
def related(slug, n=3):
    k = CATMAP[slug]
    pool = [s for s in in_cat(k) if s != slug]
    if len(pool) < n:
        pool += [s for s in NEW_SLUGS if s != slug and s not in pool]
    # чередуем: свежие и старые той же рубрики, стабильно для каждой статьи
    i = ALLSLUGS.index(slug) % max(1, len(pool))
    pool = pool[i:] + pool[:i]
    return pool[:n]
for sl in [a['slug'] for a in ARTICLES] + OLD:
    f = sl + '.html'; t = open(f, encoding='utf-8').read(); o = t
    t = re.sub(r'<!--ysdpro-->.*?<!--/ysdpro-->', '', t, flags=re.S)
    t = re.sub(r'<!--rel-->.*?<!--/rel-->', '', t, flags=re.S)
    t = re.sub(r'<style id="ysdp-css">.*?</style>', '', t, flags=re.S)
    t = re.sub(r'<style id="rel-css">.*?</style>', '', t, flags=re.S)
    t = t.replace('</head>', PROMO_CSS + REL_CSS + '</head>', 1)
    k = t.find('<section id="faq">')
    if k < 0: k = t.find('<section id="brief">')
    rel = ('<!--rel--><section class="rel"><div class="wrap"><h2 class="r">Читайте также</h2><div class="stl">%s</div></div></section><!--/rel-->'
           % ''.join(card(x) for x in related(sl)))
    t = t[:k] + rel + PROMO_HTML + t[k:]
    if t != o: open(f, 'w', encoding='utf-8').write(t)
print('promo on', len(ARTICLES) + len(OLD), 'pages')

# ---------- блок «Статьи» на главной ----------
HOME = ['skolko-stoit-reklama-v-yandex-direct', 'kak-popast-v-top-yandeksa', 'ii-bot-dlya-biznesa',
        'telegram-mini-app', 'onlayn-zapis-na-sayt', 'kak-dobavit-organizaciyu-v-yandeks-karty']
HOME_CSS = ('<style id="blog-css">' + CARD_CSS + '#blog .stl{grid-template-columns:repeat(3,1fr);margin-top:44px}'
            '#blog .bh{display:flex;align-items:flex-end;justify-content:space-between;gap:24px;flex-wrap:wrap}'
            '@media (max-width:900px){#blog .stl{grid-template-columns:1fr}}html.en #blog{display:none}</style>')
HOME_HTML = ('<!--blog--><section id="blog"><div class="wrap"><p class="eyebrow r">Статьи</p><div class="bh"><div><h2 class="r">Разбираем сайты, рекламу<br>и ботов на пальцах</h2>'
             '<p class="lead r">%d статей: сколько стоит, как сделать самому и что выбрать. Пишем по своему опыту и своим ценам.</p></div>'
             '<a class="btn ghost r" href="/stati.html">Все статьи</a></div><div class="stl r">%s</div></div></section><!--/blog-->') % (len(ALLSLUGS), ''.join(card(x) for x in HOME))
t = open('index.html', encoding='utf-8').read(); o = t
t = re.sub(r'<!--blog-->.*?<!--/blog-->', '', t, flags=re.S)
t = re.sub(r'<style id="blog-css">.*?</style>', '', t, flags=re.S)
t = t.replace('</head>', HOME_CSS + '</head>', 1)
k = t.find('<section id="faq">')
t = t[:k] + HOME_HTML + t[k:]
if t != o: open('index.html', 'w', encoding='utf-8').write(t)

# ---------- проверка внутренних ссылок в новых статьях ----------
bad = []
for a in ARTICLES:
    for href in re.findall(r'href="/([a-z0-9-]+)\.html', a['body'] + a['cta'][0]):
        if not os.path.exists(href + '.html'): bad.append((a['slug'], href))
print('broken links:', bad or 'none')
sm = open('sitemap.xml', encoding='utf-8').read()
sm = re.sub(r'(<loc>https://ysddev.com/stati.html</loc><lastmod>)[^<]*', r'\g<1>' + ARTICLES[-1].get('date', '2026-12-01'), sm)
open('sitemap.xml', 'w', encoding='utf-8').write(sm)
