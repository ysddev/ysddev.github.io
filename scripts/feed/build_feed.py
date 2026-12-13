#!/usr/bin/env python3
"""Фид услуг для Яндекс Директа (товарная кампания): feed/uslugi.yml + feed/img/*.jpg.
Запуск из корня репозитория: python3 scripts/feed/build_feed.py"""
import json, os, re, html, datetime
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = "https://ysddev.com"
rows = json.load(open(os.path.join(ROOT, "scripts/feed/services.json"), encoding="utf-8"))

# услуга → самая подходящая страница сайта (первое совпадение)
RULES = [
    (r"telegram mini app", "telegram-mini-app.html"), (r"mini app", "telegram-mini-app.html"),
    (r"max", "kak-sozdat-bota-v-max.html"), (r"ии-|ии |агент|ассистент", "ii-bot-dlya-biznesa.html"),
    (r"telegram-бот", "telegram-bot.html"), (r"бот|чат-бот", "chat-bot-dlya-biznesa.html"),
    (r"приложен", "kak-sozdat-mobilnoe-prilozhenie.html"),
    (r"презентац", "prezentacii.html"), (r"коммерческ", "kak-sostavit-kommercheskoe-predlozhenie.html"),
    (r"логотип|логобук", "kak-sdelat-logotip.html"),
    (r"директ|контекст|рся|оптимизация реклам|аудит реклам", "yandex-direct.html"),
    (r"карт|яндекс бизнес", "kak-dobavit-organizaciyu-v-yandeks-karty.html"), (r"2гис", "kak-dobavit-kompaniyu-v-2gis.html"),
    (r"авито", "kak-prodvigat-obyavleniya-na-avito.html"), (r"вконтакте|таргет|ретаргет|группа вк", "kak-nastroit-target-vkontakte.html"),
    (r"метрик|аналитик|коллтрекинг", "kak-nastroit-yandex-metriku.html"),
    (r"ускорени", "kak-uskorit-sayt.html"), (r"seo|продвижение|семантич|оптимизац|фильтр|вебмастер|микроразметк|geo", "kak-prodvigat-sayt.html"),
    (r"crm|amocrm|битрикс24|мегаплан|планфикс", "crm-dlya-malogo-biznesa.html"),
    (r"квиз", "kak-sdelat-kviz.html"), (r"лендинг|прелендинг|промо", "lending.html"), (r"визитк", "sayt-vizitka.html"),
    (r"каталог", "sayt-katalog.html"), (r"магазин|opencart|woocommerce|оплат|robokassa|юkassa|cloudpayments|доставк", "internet-magazin.html"),
    (r"корпоратив", "korporativnyy-sayt.html"), (r"tilda", "sayt-na-tilda.html"), (r"wordpress", "sayt-na-wordpress.html"),
    (r"figma|вёрстк|мобильн|адаптац", "verstka-figma.html"), (r"редизайн сайта|дизайн|ux|макет|юзабилити", "skolko-stoit-dizayn-sayta.html"),
    (r"поддержк|обновление cms|деплой|перенос", "kak-obsluzhivat-sayt.html"), (r"доработк|виджет|скрипт|форма|калькулятор|плагин|аудит", "dorabotka-sayta.html"),
    (r"медицин", "sayt-dlya-medicinskogo-centra.html"), (r"недвижим", "sayt-dlya-nedvizhimosti.html"),
    (r"турист", "sayt-dlya-turagentstva.html"), (r"юридич", "sayt-dlya-yurista.html"), (r"образоват", "sayt-dlya-onlayn-shkoly.html"),
    (r"портфолио", "sayt-dlya-fotografa.html"), (r"сайт", "sozdanie-saytov.html"),
]
CAT_PAGE = {"Графика, презентации, анимация": "prezentacii.html", "Маркетинг": "kak-prodvigat-sayt.html",
            "Автоматизация": "crm-dlya-malogo-biznesa.html", "Данные и интеграции": "crm-dlya-malogo-biznesa.html",
            "Логотип и фирменный стиль": "kak-sdelat-logotip.html"}

def page(r):
    n = r["name"].lower()
    for pat, p in RULES:
        if re.search(pat, n):
            return p
    return CAT_PAGE.get(r["cat"], "")

TR = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя", "a b v g d e e zh z i y k l m n o p r s t u f h c ch sh sch _ y _ e yu ya".split()))
def slug(s):
    s = "".join(TR.get(c, c) for c in s.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:60]

ACC = ["#3d6bff", "#7b55f6", "#0fa674", "#ef3f79"]
FONT = os.path.join(ROOT, "fonts/onest.woff2")
def font(size, w):
    f = ImageFont.truetype(FONT, size)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def card(r, i, path):
    W = 1000; im = Image.new("RGB", (W, W), "#000"); d = ImageDraw.Draw(im)
    acc = ACC[i % 4]
    d.rounded_rectangle((60, 60, W-60, W-60), 48, outline="#222", width=3)
    d.ellipse((W-330, -120, W+120, 330), fill=acc)
    d.text((110, 120), "YSD DEV", font=font(44, 700), fill="#fff")
    d.text((110, 180), r["cat"], font=font(34, 400), fill="#8a8a8a")
    size = 96
    while True:
        f = font(size, 700); ls = wrap(d, r["name"], f, W-220)
        if (len(ls) <= 3 and max(d.textlength(l, font=f) for l in ls) <= W-220) or size <= 48: break
        size -= 6
    y = 520 - len(ls)*size*0.6
    for l in ls:
        d.text((110, y), l, font=f, fill="#fff"); y += size*1.15
    d.text((110, 780), f"от {r['s']:,}".replace(",", " ") + " ₽" + (" / мес" if r.get("mon") else ""), font=font(58, 700), fill=acc)
    d.text((110, 860), "3 пакета · договор · срок " + r["term"], font=font(30, 400), fill="#8a8a8a")
    im.save(path, "JPEG", quality=84)

def main():
    out = os.path.join(ROOT, "feed"); os.makedirs(os.path.join(out, "img"), exist_ok=True)
    cats = list(dict.fromkeys(r["cat"] for r in rows))
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).strftime("%Y-%m-%dT%H:%M+03:00")
    e = html.escape
    o = ['<?xml version="1.0" encoding="UTF-8"?>', f'<yml_catalog date="{now}">', "<shop>",
         "<name>YSD DEV</name>", "<company>Студия YSD DEV</company>", f"<url>{SITE}/</url>",
         '<currencies><currency id="RUR" rate="1"/></currencies>', "<categories>"]
    o += [f'<category id="{k+1}">{e(c)}</category>' for k, c in enumerate(cats)]
    o.append("</categories><offers>")
    used = set()
    for i, r in enumerate(rows):
        s = slug(r["name"])
        while s in used: s += "-2"
        used.add(s)
        card(r, i, os.path.join(out, "img", s + ".jpg"))
        p = page(r)
        url = f"{SITE}/{p}?s={s}" if p else f"{SITE}/?s={s}#price"
        desc = f"{r['name']}: пакеты Старт {r['s']:,} ₽, Стандарт {r['st']:,} ₽, Премиум {r['pr']:,} ₽. Срок {r['term']}. Входит: {r['inc']}. Договор, оплата по этапам.".replace(",", " ").replace("  ", " ")
        o.append(f'<offer id="{i+1}" available="true"><name>{e(r["name"])}</name><url>{e(url)}</url>'
                 f'<price from="true">{r["s"]}</price><currencyId>RUR</currencyId><categoryId>{cats.index(r["cat"])+1}</categoryId>'
                 f'<picture>{SITE}/feed/img/{s}.jpg</picture><vendor>YSD DEV</vendor>'
                 f'<description>{e(desc[:2900])}</description><sales_notes>{e("Договор, оплата по этапам")}</sales_notes></offer>')
    o.append("</offers></shop></yml_catalog>")
    open(os.path.join(out, "uslugi.yml"), "w", encoding="utf-8").write("\n".join(o) + "\n")
    print("offers:", len(rows), "categories:", len(cats))

if __name__ == "__main__":
    main()
