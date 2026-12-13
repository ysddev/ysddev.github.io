#!/usr/bin/env python3
"""Языковые версии главной: /en/, /tg/, /uz/ … — тот же сайт, переведённый.

Запуск: python3 scripts/i18n/build.py
Тексты: scripts/i18n/<lang>.json (ключи как data-i на главной; «_title», «_desc» — заголовок и описание;
«~строка» — перевод строк из списков работ, прайса и отзывов). Чего нет в словаре — остаётся как на русской главной.
Русская главная index.html — основа: сборщик только вписывает в неё переключатель языков и hreflang.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from htmlfrag import fragments  # noqa: E402

SITE = 'https://ysddev.com'
# код, название, направление, язык подстановки для списков (работы, прайс), локаль og
LANGS = [  # топ-10 (решение владельца 13.12.2026); словари остальных языков лежат в папке, но не собираются
    ('ru', 'Русский', 'ltr', 'ru', 'ru_RU'), ('en', 'English', 'ltr', 'en', 'en_US'),
    ('tg', 'Тоҷикӣ', 'ltr', 'ru', 'tg_TJ'), ('uz', 'Oʻzbekcha', 'ltr', 'ru', 'uz_UZ'), ('kk', 'Қазақша', 'ltr', 'ru', 'kk_KZ'),
    ('ky', 'Кыргызча', 'ltr', 'ru', 'ky_KG'), ('az', 'Azərbaycanca', 'ltr', 'ru', 'az_AZ'), ('hy', 'Հայերեն', 'ltr', 'ru', 'hy_AM'),
    ('tr', 'Türkçe', 'ltr', 'en', 'tr_TR'), ('de', 'Deutsch', 'ltr', 'en', 'de_DE'),
]
# убранные языки: старый адрес ведёт на ближайшую версию
GONE = {'ka': '/', 'tk': '/', 'mn': '/en/', 'fr': '/en/', 'es': '/en/', 'it': '/en/', 'pt': '/en/', 'pl': '/en/',
        'sr': '/en/', 'ro': '/en/', 'ar': '/en/', 'he': '/en/', 'zh': '/en/', 'ja': '/en/', 'hi': '/en/'}


# строки из скриптов с пробелом по краю: в файлах .txt пишутся без пробелов
SPACED = ['от ', 'from ', 'заказ на ', 'order ', 'Исполнитель: ', 'Specialist: ', 'Оценка ', 'Rating ',
          ' на Профи.ру', ' on Profi.ru']
# поля заявки, которую читает владелец: всегда по-русски
LEAD = ['_greet', '_task', '_name', '_contact', '_from', '_noTask']


def load_dict(code):
    """<lang>.json или <lang>.txt (строки «ключ = текст»)."""
    pj, pt = os.path.join(HERE, code + '.json'), os.path.join(HERE, code + '.txt')
    if os.path.exists(pj):
        d = json.load(open(pj, encoding='utf-8'))
    else:
        d = {}
        for ln in open(pt, encoding='utf-8'):
            ln = ln.rstrip('\n')
            if not ln.strip() or ln.startswith('#'):
                continue
            k, v = ln.split(' = ', 1)
            d[k.strip()] = v.strip()
    sp = {s.strip(): s for s in SPACED}
    for k in list(d):
        if k.startswith('~') and k[1:] in sp:
            src = sp[k[1:]]
            v = d.pop(k)
            d['~' + src] = (' ' if src.startswith(' ') else '') + v.strip() + (' ' if src.endswith(' ') else '')
    for k in LEAD:
        d.pop(k, None)
    return d


# подпись в шапке: для языков СНГ — код страны, как привычно людям (адрес страницы остаётся по стандарту: /tg/, /kk/ …)
LABEL = {'tg': 'TJ', 'kk': 'KZ', 'ky': 'KG', 'hy': 'AM', 'ka': 'GE', 'tk': 'TM'}


def _ex_src():
    out = {}
    for ln in open(os.path.join(HERE, 'ex', 'src.txt'), encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln and not ln.startswith('#'):
            k, v = ln.split(' = ', 1)
            out[int(k)] = v
    return out


def _ru2en(src_html):
    """рус. → англ. для работ и прайса (англ. текст — ключ словаря у языков с запасным английским)."""
    m = {}
    for t, te, s_, se in re.findall(r'\{c:"[a-z]+",t:"((?:[^"\\]|\\.)*)",te:"((?:[^"\\]|\\.)*)",s:"((?:[^"\\]|\\.)*)",se:"((?:[^"\\]|\\.)*)"', src_html):
        m[t] = te
        m[s_] = se
    for ru, en in re.findall(r'ru:"([^"]*)", *en:"([^"]*)", *items', src_html) + re.findall(r'^\["([^"]+)","([^"]+)","[^"]*"\]', src_html, re.M):
        m[ru] = en
    return m


_TL = {'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo', 'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y',
       'к': 'k', 'л': 'l', 'м': 'm', 'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u', 'ф': 'f',
       'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch', 'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya'}
LATIN = {'en', 'uz', 'az', 'tr', 'de', 'hy'}  # на этих версиях русские названия пишем латиницей


def translit(t):
    def one(c):
        r = _TL.get(c.lower())
        if r is None:
            return c
        return r if c.islower() else r[:1].upper() + r[1:]
    return ''.join(one(c) for c in t)


def load_ex(code, fb, src_html):
    """Переводы работ, меток и прайса: scripts/i18n/ex/<lang>.txt («номер = перевод», номер из ex/src.txt)."""
    p = os.path.join(HERE, 'ex', code + '.txt')
    if not os.path.exists(p):
        return {}
    src, r2e, d = _ex_src(), _ru2en(src_html), {}
    for ln in open(p, encoding='utf-8'):
        ln = ln.rstrip('\n')
        if not ln.strip() or ln.startswith('#'):
            continue
        k, v = ln.split(' = ', 1)
        ru = src[int(k)]
        v = v.strip()
        if code in LATIN:
            v = translit(v)
        d['~' + ru] = v
        if fb == 'en' and ru in r2e:
            d['~' + r2e[ru]] = v
    return d


def load_rev(code):
    """Переводы отзывов: scripts/i18n/rev/<lang>.txt — «N = текст», «w:услуга = перевод», «m = 12 месяцев через запятую»."""
    p = os.path.join(HERE, 'rev', code + '.txt')
    if not os.path.exists(p):
        return None
    t, w, m = {}, {}, None
    for ln in open(p, encoding='utf-8'):
        ln = ln.rstrip('\n')
        if not ln.strip() or ln.startswith('#'):
            continue
        k, v = ln.split(' = ', 1)
        k, v = k.strip(), v.strip()
        if k == 'm':
            m = [x.strip() for x in v.split(',')]
            assert len(m) == 12, code
        elif k.startswith('w:'):
            w[k[2:]] = v
        else:
            t[int(k)] = v
    n = max(t) + 1 if t else 0
    out = {'t': [t.get(i, '') for i in range(n)], 'w': w}
    if m:
        out['m'] = m
    return out


def available():
    return [l for l in LANGS if l[0] == 'ru' or any(os.path.exists(os.path.join(HERE, l[0] + x)) for x in ('.json', '.txt'))]


def url(code):
    return SITE + ('/' if code == 'ru' else f'/{code}/')


# названия языков на языке страницы (строка — язык страницы, порядок как в LANGS)
LNAMES = {
    'ru': 'Русский, Английский, Таджикский, Узбекский, Казахский, Киргизский, Азербайджанский, Армянский, Турецкий, Немецкий',
    'en': 'Russian, English, Tajik, Uzbek, Kazakh, Kyrgyz, Azerbaijani, Armenian, Turkish, German',
    'tg': 'Русӣ, Англисӣ, Тоҷикӣ, Ӯзбекӣ, Қазоқӣ, Қирғизӣ, Озарбойҷонӣ, Арманӣ, Туркӣ, Олмонӣ',
    'uz': 'Ruscha, Inglizcha, Tojikcha, Oʻzbekcha, Qozoqcha, Qirgʻizcha, Ozarbayjoncha, Armancha, Turkcha, Nemischa',
    'kk': 'Орысша, Ағылшынша, Тәжікше, Өзбекше, Қазақша, Қырғызша, Әзербайжанша, Армянша, Түрікше, Немісше',
    'ky': 'Орусча, Англисче, Тажикче, Өзбекче, Казакча, Кыргызча, Азербайжанча, Армянча, Түркчө, Немисче',
    'az': 'Rus dili, İngilis dili, Tacik dili, Özbək dili, Qazax dili, Qırğız dili, Azərbaycan dili, Erməni dili, Türk dili, Alman dili',
    'hy': 'Ռուսերեն, Անգլերեն, Տաջիկերեն, Ուզբեկերեն, Ղազախերեն, Ղրղզերեն, Ադրբեջաներեն, Հայերեն, Թուրքերեն, Գերմաներեն',
    'tr': 'Rusça, İngilizce, Tacikçe, Özbekçe, Kazakça, Kırgızca, Azerbaycanca, Ermenice, Türkçe, Almanca',
    'de': 'Russisch, Englisch, Tadschikisch, Usbekisch, Kasachisch, Kirgisisch, Aserbaidschanisch, Armenisch, Türkisch, Deutsch',
}
LTITLE = {'ru': 'Язык', 'en': 'Language', 'tg': 'Забон', 'uz': 'Til', 'kk': 'Тіл', 'ky': 'Тил', 'az': 'Dil', 'hy': 'Լեզու',
          'tr': 'Dil', 'de': 'Sprache'}


def lang_select(cur):
    codes = [c for c, *_ in LANGS]
    loc = dict(zip(codes, [x.strip() for x in LNAMES[cur].split(',')]))
    items = ''
    for c, native, *_ in available():
        href = '/' if c == 'ru' else '/' + c + '/'
        nm = loc.get(c, native)
        sub = '' if nm == native else f'<i>{native}</i>'
        cur_attr = ' aria-current="true"' if c == cur else ''
        items += f'<a href="{href}" lang="{c}" hreflang="{c}"{cur_attr}><b>{nm}</b>{sub}</a>'
    lab = LABEL.get(cur, cur.upper())
    return (f'<!--i18n:lang--><div class="lang" id="langBox"><button type="button" class="lcur" id="langBtn" aria-haspopup="true" '
            f'aria-expanded="false" aria-controls="langMenu" aria-label="{LTITLE[cur]}: {loc[cur]}">{lab}</button>'
            f'<div class="lmenu" id="langMenu" hidden>{items}</div></div><!--/i18n:lang-->')


def alternates():
    a = ''.join(f'<link rel="alternate" hreflang="{c}" href="{url(c)}">' for c, *_ in available())
    return f'<!--i18n:alt-->{a}<link rel="alternate" hreflang="x-default" href="{SITE}/"><!--/i18n:alt-->'


LANG_DIV = re.compile(r'(<!--i18n:lang-->.*?<!--/i18n:lang-->|<div class="lang" role="group" aria-label="Language">.*?</div>)', re.S)
ALT = re.compile(r'<!--i18n:alt-->.*?<!--/i18n:alt-->', re.S)


def with_chrome(s, code):
    """Переключатель языков и hreflang (одинаковые на всех версиях)."""
    s, n = LANG_DIV.subn(lambda m: lang_select(code), s, count=1)
    assert n == 1, 'lang switch not found'
    if ALT.search(s):
        s = ALT.sub(lambda m: alternates(), s, count=1)
    else:
        s = s.replace('<link rel="canonical"', alternates() + '\n<link rel="canonical"', 1)
    return s


def localize(src, code, dirn, fb, ogl):
    d = load_dict(code)
    if fb == 'en' and code != 'en':  # чего нет в словаре — по-английски, а не по-русски
        d = {**{k: v for k, v in load_dict('en').items() if not k.startswith('_')}, **load_ex('en', 'en', src), **d}
    d = {**load_ex(code, fb, src), **d}  # словарь страницы важнее (короткие слова в шапке)
    if code != 'ru':  # статьи только на русском: блок статей и ссылку «Статьи» на других языках не показываем
        s0 = src
        src = re.sub(r'<!--blog--><section id="blog">.*?</section>', '', src, count=1, flags=re.S)
        src = re.sub(r'<a href="/stati\.html" data-i="nav8">[^<]*</a>', '', src)
    s = src
    # тексты data-i: с конца, чтобы не сбить позиции
    fr = fragments(s)
    seen = {}
    occ = []
    for k, a, b in fr:  # номер вхождения ключа: «nav4@1» — второе вхождение, если текст у него другой
        occ.append((k, a, b, seen.get(k, 0)))
        seen[k] = seen.get(k, 0) + 1
    for k, a, b, n in sorted(occ, key=lambda x: -x[1]):
        if re.fullmatch(r'\d+', k):
            continue
        v = d.get(f'{k}@{n}', d.get(k))
        if v is None:
            continue
        s = s[:a] + v + s[b:]

    def ph(m):
        t = m.group(0)
        k = re.search(r'data-ph="([^"]+)"', t)
        if k and k.group(1) in d:
            t = re.sub(r'placeholder="[^"]*"', 'placeholder="%s"' % html.escape(d[k.group(1)], quote=True), t)
        return t
    s = re.sub(r'<(?:input|textarea)\b[^>]*>', ph, s)
    s = static_text(s, d, fb)
    t, desc = d.get('_title'), d.get('_desc')
    s = s.replace('<html lang="ru">', f'<html lang="{code}" class="en">', 1)
    if dirn == 'rtl':  # сетка сайта остаётся как есть, а текст в блоках идёт справа налево
        s = s.replace('</head>', '<style>p,h1,h2,h3,h4,li,summary,figcaption,blockquote,label,.lead,.who,.trm,.amt,.nm,.pt,.cty,.ft-col a,.slinks a{direction:rtl;text-align:right}</style></head>', 1)
    if t:
        s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % html.escape(t, quote=False), s, count=1)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(t, quote=True), s, count=1)
    if desc:
        s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), s, count=1)
        s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), s, count=1)
    # FAQ и WebSite в разметке — на языке страницы
    def faq(m):
        qa = [(d.get(f'q{i}'), d.get(f'fa{i}')) for i in range(1, 9)]
        if not all(q and a for q, a in qa):
            return ''
        strip = lambda x: html.unescape(re.sub('<[^>]+>', '', x))
        j = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": code,
             "mainEntity": [{"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in qa]}
        return '<script type="application/ld+json">' + json.dumps(j, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    s = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"FAQPage"[\s\S]*?</script>', faq, s, count=1)
    s = s.replace('"@type":"WebSite","name":"YSD DEV","url":"https://ysddev.com/","inLanguage":"ru"',
                  f'"@type":"WebSite","name":"YSD DEV","url":"{url(code)}","inLanguage":"{code}"', 1)
    s = s.replace(f'<link rel="canonical" href="{SITE}/">', f'<link rel="canonical" href="{url(code)}">', 1)
    s = s.replace(f'<meta property="og:url" content="{SITE}/">', f'<meta property="og:url" content="{url(code)}">', 1)
    s = s.replace('<meta property="og:locale" content="ru_RU">', f'<meta property="og:locale" content="{ogl}">', 1)
    # относительные пути картинок → от корня (страница лежит в /xx/)
    s = re.sub(r'(?<=["\s,(])img/', '/img/', s)
    s = s.replace('var IMG = "/img/"', 'var IMG = "/img/"')
    # словарь — до основного скрипта
    rv = load_rev(code)
    if fb == 'en' and code != 'en':
        # нет своего перевода отзыва — берём английский
        base = load_rev('en') or {'t': [], 'w': {}}
        if rv:
            n = max(len(rv['t']), len(base['t']))
            rv['t'] = [(rv['t'][i] if i < len(rv['t']) and rv['t'][i] else (base['t'][i] if i < len(base['t']) else '')) for i in range(n)]
            rv['w'] = {**base['w'], **rv['w']}
        else:
            rv = base
    boot = ('<script>window.__EN=%s;window.__UL="%s";window.__FB="%s";%s</script>'
            % (json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'), code, fb,
               ('window.__REV=%s;' % json.dumps(rv, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')) if rv else ''))
    s = s.replace('</head>', boot + '</head>', 1)
    return with_chrome(s, code)


def _swap(s, src, val):
    """Текст между тегами и значения атрибутов, полностью равные src."""
    if not val or val == src:
        return s
    e = html.escape(src, quote=False)
    v = html.escape(val, quote=False)
    for e2 in {e, src}:  # в разметке «&» бывает и неэкранированным
        s = re.sub(r'>(\s*)' + re.escape(e2) + r'(\s*)<', lambda m: '>' + m.group(1) + v + m.group(2) + '<', s)
    s = s.replace('="%s"' % html.escape(src, quote=True), '="%s"' % html.escape(re.sub('<[^>]+>', '', val), quote=True))
    return s


def static_text(s, d, fb):
    """Готовый HTML без скриптов: прайс, список работ, подвал — как их покажет скрипт страницы."""
    head, sep, body = s.partition('<body')
    parts = re.split(r'(<script\b[\s\S]*?</script>)', body)
    js = s
    pairs = []
    # «=текст» в словаре — статичный текст страницы
    pairs += [(k[1:], v) for k, v in d.items() if k.startswith('=')]
    # работы: t (рус) / te (англ)
    for t, te in re.findall(r'\{c:"[a-z]+",t:"((?:[^"\\]|\\.)*)",te:"((?:[^"\\]|\\.)*)"', js):
        src = t if fb == 'ru' else te
        pairs.append((t, d.get('~' + src, src)))
    # прайс: группы и услуги
    for ru, en in re.findall(r'ru:"([^"]*)", *en:"([^"]*)", *items', js):
        src = ru if fb == 'ru' else en
        pairs.append((ru, d.get('~' + src, src)))
    for ru, en in re.findall(r'^\["([^"]+)","([^"]+)","[^"]*"\]', js, re.M):
        src = ru if fb == 'ru' else en
        pairs.append((ru, d.get('~' + src, src)))
    for i in range(0, len(parts), 2):
        x = parts[i]
        for src, val in pairs:
            x = _swap(x, src, val)
        parts[i] = x
    return head + sep + ''.join(parts)


def sitemap(codes):
    p = os.path.join(ROOT, 'sitemap.xml')
    sm = open(p, encoding='utf-8').read()
    for g in GONE:
        sm = re.sub(r'<url><loc>%s</loc>.*?</url>\n?' % re.escape(url(g)), '', sm)
    add = ''
    for c in codes:
        loc = url(c)
        if f'<loc>{loc}</loc>' not in sm:
            add += f'<url><loc>{loc}</loc><lastmod>2026-12-12</lastmod><changefreq>weekly</changefreq><priority>0.9</priority></url>\n'
    if add:
        sm = sm.replace('</urlset>', add + '</urlset>')
    open(p, 'w', encoding='utf-8').write(sm)
    for g, to in GONE.items():
        os.makedirs(os.path.join(ROOT, g), exist_ok=True)
        open(os.path.join(ROOT, g, 'index.html'), 'w', encoding='utf-8').write(
            '<!DOCTYPE html><html><head><meta charset="utf-8"><title>YSD DEV</title>'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="{SITE}{to}">'
            f'<meta http-equiv="refresh" content="0;url={to}"></head>'
            f'<body><a href="{to}">ysddev.com</a></body></html>')


def main():
    p = os.path.join(ROOT, 'index.html')
    src = open(p, encoding='utf-8').read()
    src = with_chrome(src, 'ru')
    open(p, 'w', encoding='utf-8').write(src)
    built = []
    for code, name, dirn, fb, ogl in available():
        if code == 'ru':
            continue
        out = localize(src, code, dirn, fb, ogl)
        # 13.12: бот для клиентов на 10 языках — с языковой страницы сразу на нужном языке, без выбора
        out = out.replace('ysd_dev_bot?start=site_ru', 'ysd_dev_bot?start=site_' + code)
        os.makedirs(os.path.join(ROOT, code), exist_ok=True)
        open(os.path.join(ROOT, code, 'index.html'), 'w', encoding='utf-8').write(out)
        built.append(code)
    sitemap(built)
    print('ok', built)


if __name__ == '__main__':
    main()
