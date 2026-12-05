# -*- coding: utf-8 -*-
"""Фид услуг для поиска Яндекса (Вебмастер → «Услуги и предложения в поиске», категория «Исполнители»), 05.12.2026.
Берёт услуги, цены и описания со страниц сайта (разметка Service) — своих цифр не добавляет.
python3 scripts/feed/build.py → services.xml в корне сайта (YML-фид; расширение .xml — чтобы сервер отдавал его как XML).
Формат: https://yandex.ru/support/webmaster/search-appearance/services.html — одно предложение исполнителя на сет,
сет = услуга, адрес сета = страница услуги."""
import datetime, glob, html, json, os, re
from xml.sax.saxutils import escape

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BASE = 'https://ysddev.com/'
# рейтинг и число отзывов — из анкеты на Профи.ру на 05.12.2026; годы опыта — с 2022 года (анкета)
RATING, REVIEWS, YEARS, REGION = '4.89', '35', '4', 'Казань'
CONVERSION = '1.2'  # доля заявок от переходов на сайт по Метрике и Директу, %
SKIP = {'skolko-stoit-sayt.html'}  # разбор цен, а не услуга
CATS = [(1, None, 'Услуги'), (2, 1, 'Создание сайтов'), (3, 1, 'Чат-боты'), (4, 1, 'Презентации'), (5, 1, 'Реклама')]


def cat(f):
    if re.search(r'bot', f): return 3
    if re.search(r'prezentac|pitch', f): return 4
    if 'direct' in f: return 5
    return 2


offers, used = [], set()
all_imgs = sorted({int(m.group(1)) for f in glob.glob('img/*-1200.webp') for m in [re.match(r'img/(\d+)-1200\.webp', f)] if m})
pages = sorted(glob.glob('*.html'), key=lambda f: (f.startswith('sayt-dlya-'), f))  # сначала основные услуги
for f in pages:
    if f in SKIP:
        continue
    s = open(f, encoding='utf-8').read()
    svc = None
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            j = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(j, dict) and j.get('@type') == 'Service':
            svc = j
    if not svc:
        continue
    off = svc.get('offers') or {}
    off = off[0] if isinstance(off, list) else off
    price = off.get('price') or off.get('lowPrice')
    if not price:
        continue
    desc = html.unescape((re.search(r'<meta name="description" content="([^"]*)"', s) or [None, ''])[1])
    on_page = [int(x) for x in re.findall(r'/img/(\d+)-800\.webp', s)]
    pic = next((i for i in on_page if i not in used and i in all_imgs), None) or next((i for i in all_imgs if i not in used), None)
    if pic is None:
        continue  # картинки в фиде не должны повторяться — без своей картинки услугу не добавляем
    used.add(pic)
    offers.append(dict(id=f[:-5], name=svc['name'], url=BASE + f, price=str(int(float(price))), cat=cat(f), pic=pic, desc=desc))

now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
x = ['<?xml version="1.0" encoding="UTF-8"?>', '<yml_catalog date="%s">' % now, '<shop>',
     '<name>YSD DEV</name>', '<company>YSD DEV</company>', '<url>%s</url>' % BASE, '<email>hello@ysddev.com</email>',
     '<currencies><currency id="RUR" rate="1"/></currencies>', '<categories>']
x += ['<category id="%d"%s>%s</category>' % (i, ' parentId="%d"' % p if p else '', n) for i, p, n in CATS]
x += ['</categories>', '<sets>']
x += ['<set id="s-%s"><name>%s</name><url>%s</url></set>' % (o['id'], escape(o['name']), o['url']) for o in offers]
x += ['</sets>', '<offers>']
for o in offers:
    x += ['<offer id="%s">' % o['id'], '<name>Студия YSD DEV</name>', '<url>%s#brief</url>' % o['url'],
          '<price from="true">%s</price>' % o['price'], '<currencyId>RUR</currencyId>', '<categoryId>%d</categoryId>' % o['cat'],
          '<set-ids>s-%s</set-ids>' % o['id'], '<picture>%simg/%d-1200.webp</picture>' % (BASE, o['pic']),
          '<description>%s</description>' % escape(o['desc']),
          '<param name="Рейтинг">%s</param>' % RATING, '<param name="Число отзывов">%s</param>' % REVIEWS,
          '<param name="Годы опыта">%s</param>' % YEARS, '<param name="Регион">%s</param>' % REGION,
          '<param name="Конверсия">%s</param>' % CONVERSION,
          '<param name="Выполняется удаленно">true</param>',
          '<param name="Ссылка на создание заказа">%s#brief</param>' % o['url'],
          '<param name="Ссылка на чат">https://t.me/ysddev</param>',
          '<param name="Об исполнителе">Студия YSD DEV, Казань: сайты, Telegram-боты и презентации под ключ. Работаем удалённо по всей России, смета и срок в первый день.</param>',
          '</offer>']
x += ['</offers>', '</shop>', '</yml_catalog>']
open('services.xml', 'w', encoding='utf-8').write('\n'.join(x) + '\n')
print('offers:', len(offers), '| pictures unique:', len(used) == len(offers))
