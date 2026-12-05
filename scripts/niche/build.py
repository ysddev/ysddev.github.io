# -*- coding: utf-8 -*-
"""Страницы «Сайт для …» по шаблону sayt-dlya-detejlinga.html (02.12.2026).
python3 scripts/niche/build.py — пересобирает новые страницы, списки «Сайты по отраслям» и sitemap."""
import glob, html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data1 import N1
from data2 import N2
from data3 import N3

NICHES = N1 + N2 + N3
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TPL = open('sayt-dlya-detejlinga.html', encoding='utf-8').read()
DATE_RU, DATE_ISO = '5 декабря 2026', '2026-12-05'  # дата новых страниц; готовые страницы не пересобираем
NB = ' '

# ---------- портфолио: id → (url, название, описание) ----------
W = {}
for f in glob.glob('*.html'):
    s = open(f, encoding='utf-8').read()
    for m in re.finditer(r'<a href="(https://ysdprojects\.space/[^"]+)" target="_blank" rel="noopener" title="([^"]*)"><img src="/img/(\d+)-800\.webp"[^>]*alt="([^"]*)"', s):
        url, title, iid, alt = m.groups()
        W.setdefault(iid, (url, alt.replace(' — проект YSD DEV', ''), title))
idx = open('index.html', encoding='utf-8').read()
for iid in ('105', '107', '127'):
    i = idx.find('img/%s-400.webp' % iid); a = idx.rfind('<figure', 0, i); b = idx.find('</figure>', i)
    fig = idx[a:b]
    name = re.search(r'aria-label="([^"]+)"', fig).group(1)
    url = re.search(r'<a class="open" href="([^"]+)"', fig).group(1)
    raw = html.unescape(name)
    d = re.search(re.escape(raw) + r'",te:"[^"]*",s:"([^"]*)"', idx)
    W[iid] = (url, name, d.group(1) if d else '')


def nb(t):
    """неразрывные пробелы в ценах и после коротких слов, как на остальных страницах"""
    t = re.sub(r'(\d) (\d{3})', r'\1' + NB + r'\2', t)
    return t


def esc(t):
    return html.escape(t, quote=True)


def work(iid):
    url, name, title = W[iid]
    return ('<a href="%s" target="_blank" rel="noopener" title="%s"><img src="/img/%s-800.webp" srcset="/img/%s-800.webp 800w, /img/%s-1200.webp 1200w, /img/%s-1920.webp 1920w" '
            'sizes="(max-width:720px) 94vw, (max-width:1100px) 47vw, 400px" width="800" height="450" loading="lazy" decoding="async" alt="%s — проект YSD DEV">'
            '<i class="lv">онлайн</i><span>%s — открыть проект</span></a>') % (url, esc(html.unescape(title)), iid, iid, iid, iid, name, name)


def ul(items, one_col=False):
    st = ' style="grid-template-columns:1fr;max-width:78ch"' if one_col else ''
    return '<ul class="incl r"%s>%s</ul>' % (st, ''.join('<li>%s</li>' % nb(x) for x in items))


def page(n):
    url = 'https://ysddev.com/sayt-dlya-%s.html' % n['slug']
    s = TPL
    og_title = '%s — %s, срок %s' % (n['name'], n['price'], n['term'])
    # head
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % esc(n['title']), s, count=1)
    for prop in ('name="description"', 'property="og:description"'):
        s = re.sub(r'(<meta %s content=")[^"]*(")' % prop, lambda m: m.group(1) + esc(n['desc']) + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + esc(og_title) + m.group(2), s, count=1)
    s = s.replace('https://ysddev.com/sayt-dlya-detejlinga.html', url)
    price_num = re.sub(r'\D', '', n['price'])
    lds = list(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S))
    svc = json.loads(lds[0].group(1)); svc.update(name=n['name'], serviceType=n['name'], url=url, description=n['desc'])
    svc['offers']['price'] = price_num; svc['offers']['url'] = url
    bc = json.loads(lds[1].group(1)); bc['itemListElement'][1].update(name=n['name'], item=url)
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in n['faq']]}
    for m, obj in zip(reversed(lds), reversed([svc, bc, fq])):
        s = s[:m.start(1)] + json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
    # hero
    s = re.sub(r'<h1>.*?</h1>', '<h1>%s</h1>' % n['name'], s, count=1)
    s = re.sub(r'(<section class="hero svc">.*?<p class="lead">).*?(</p>)', lambda m: m.group(1) + nb(n['lead']) + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'<span><b>[^<]*</b>цена по прайсу</span><span><b>[^<]*</b>срок</span>',
               '<span><b>%s</b>цена по прайсу</span><span><b>%s</b>срок</span>' % (nb(n['price']), n['term']), s, count=1)
    s = re.sub(r'<p class="upd">.*?</p>', '<p class="upd">Цены и сроки актуальны на %s</p>' % DATE_RU, s, count=1)
    # what
    what = ('<section id="what"><div class="wrap"><p class="eyebrow r">Что делаем</p><h2 class="r">Что входит<br>в работу</h2><div class="txt r">%s</div>%s</div></section>'
            % (''.join('<p>%s</p>' % nb(p) for p in n['what']), ul(n['incl'])))
    s = re.sub(r'<section id="what">.*?</section>', lambda m: what, s, count=1, flags=re.S)
    detail = ('<section id="detail"><div class="wrap"><p class="eyebrow r">Подробности</p><h2 class="r">Что двигает цену</h2>%s'
              '<h2 class="r" style="margin-top:56px">Где обычно спотыкаются</h2>%s</div></section>' % (ul(n['drivers'], True), ul(n['pitfalls'], True)))
    s = re.sub(r'<section id="detail">.*?</section>', lambda m: detail, s, count=1, flags=re.S)
    niche = ('<section id="niche"><div class="wrap"><p class="eyebrow r">Особенности ниши</p><h2 class="r">%s</h2>\n<div class="nx r">%s</div></div></section>'
             % (nb(n['h2']), ''.join('<h3>%s</h3>%s' % (h, nb(b)) for h, b in n['blocks'])))
    s = re.sub(r'<section id="niche">.*?</section>', lambda m: niche, s, count=1, flags=re.S)
    rows = ''.join('<div class="row"><span class="nm">%s</span><i class="dots"></i><span class="tm">%s</span><span class="pr">%s</span></div>' % (a, b, nb(c)) for a, b, c in n['rows'])
    s = re.sub(r'(<div class="ptable r"[^>]*>).*?(</div><div class="pnotes)', lambda m: m.group(1) + rows + m.group(2), s, count=1, flags=re.S)
    s = re.sub(r'(<section id="works">.*?<div class="swk r">).*?(</div></div></section>)', lambda m: m.group(1) + ''.join(work(i) for i in n['works']) + m.group(2), s, count=1, flags=re.S)
    qas = ''.join('<details class="qa"><summary>%s</summary><p>%s</p></details>' % (esc(q), nb(esc(a))) for q, a in n['faq'])
    s = re.sub(r'(<section id="faq">.*?<div class="qas r">).*?(</div></div></section>)', lambda m: m.group(1) + qas + m.group(2), s, count=1, flags=re.S)
    # 03.12: работы стоят сразу под первым экраном — проверяем весь текст страницы, кроме самого раздела работ
    w0 = s.find('<section id="works">'); w1 = s.find('</section>', w0)
    body = s[s.find('<main'):w0] + s[w1:s.find('<section id="brief">')]
    left = [w for w in ('детейл', 'Детейл', 'POLISH', 'автомойк') if w in body or w in s[:s.find('<body')]]
    assert not left, (n['slug'], left)
    return s


# ---------- страницы ----------
made = 0
for n in NICHES:
    path = 'sayt-dlya-%s.html' % n['slug']
    if os.path.exists(path) and '--all' not in sys.argv:
        continue  # готовую страницу не трогаем: в неё могли вноситься правки после сборки
    open(path, 'w', encoding='utf-8').write(page(n)); made += 1
print('pages:', made, 'of', len(NICHES))

# ---------- «Сайты по отраслям» на всех страницах ----------
ANCHOR = '<a href="/sayt-dlya-samozanyatogo.html">Сайт для самозанятого</a>'
links = ''.join('<a href="/sayt-dlya-%s.html">%s</a>' % (n['slug'], n['link']) for n in NICHES)
changed = 0
for f in glob.glob('*.html'):
    s = open(f, encoding='utf-8').read(); o = s
    s = re.sub(r'<!--niche2-->.*?<!--/niche2-->', '', s, flags=re.S)
    if ANCHOR in s:
        s = s.replace(ANCHOR, ANCHOR + '<!--niche2-->' + links + '<!--/niche2-->')
    if s != o:
        open(f, 'w', encoding='utf-8').write(s); changed += 1
print('lists updated in', changed, 'files')

# ---------- sitemap ----------
sm = open('sitemap.xml', encoding='utf-8').read()
add = ''
for n in NICHES:
    loc = 'https://ysddev.com/sayt-dlya-%s.html' % n['slug']
    if loc not in sm:
        add += '<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>0.7</priority></url>\n' % (loc, DATE_ISO)
if add:
    sm = sm.replace('</urlset>', add + '</urlset>')
    open('sitemap.xml', 'w', encoding='utf-8').write(sm)
print('sitemap +', add.count('<url>'))
