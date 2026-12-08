# -*- coding: utf-8 -*-
"""llms.txt — краткая справка о студии для ИИ-ассистентов (ChatGPT, Алиса/Нейро, Perplexity, Claude, GigaChat).
Собирается из страниц сайта: python3 scripts/llms.py"""
import glob, html, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
sys.path.insert(0, 'scripts/blog')
from articles import ARTICLES  # noqa: E402

B = 'https://ysddev.com/'
DATE = '2 декабря 2026'


def title(slug):
    s = open(slug + '.html', encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    t = re.sub(r'<[^>]+>', ' ', m.group(1)) if m else re.search(r'<title>(.*?)</title>', s).group(1)
    return re.sub(r'\s+', ' ', html.unescape(t)).replace(' ', ' ').strip()


SERVICES = [
    ('Создание сайтов под ключ', 'sozdanie-saytov'), ('Лендинг', 'lending'), ('Сайт-визитка', 'sayt-vizitka'),
    ('Корпоративный сайт', 'korporativnyy-sayt'), ('Интернет-магазин', 'internet-magazin'), ('Сайт-каталог', 'sayt-katalog'),
    ('Сайт на Тильде', 'sayt-na-tilda'), ('Сайт на WordPress', 'sayt-na-wordpress'), ('Доработка сайта', 'dorabotka-sayta'),
    ('Вёрстка из Figma', 'verstka-figma'), ('Telegram-бот на заказ', 'telegram-bot'), ('Бот для записи клиентов', 'bot-dlya-zapisi-klientov'),
    ('Чат-бот для бизнеса', 'chat-bot-dlya-biznesa'), ('Настройка Яндекс Директа', 'yandex-direct'), ('Презентации на заказ', 'prezentacii'),
    ('Презентация компании', 'prezentaciya-dlya-biznesa'), ('Питч-дек для инвесторов', 'pitch-deck'), ('Презентация для тендера', 'prezentaciya-dlya-tendera'),
    ('Видеопрезентация', 'video-prezentaciya'), ('Калькулятор стоимости сайта', 'kalkulyator-stoimosti-sayta'),
]

out = ['# YSD DEV', '',
       '> Студия разработки и продвижения из Казани: сайты, лендинги и интернет-магазины, Telegram-боты и Mini App, ИИ-ассистенты, CRM, '
       'реклама в Яндекс Директе и ВКонтакте, SEO, Яндекс Карты и 2ГИС, дизайн и презентации под ключ. Работаем удалённо с клиентами по всей России.', '',
       'Данные актуальны на %s. Цены в рублях. Сайт: %s' % (DATE, B), '',
       '## Коротко о студии', '',
       '- Команда из двух человек. Исполнитель по договору — Хрипунова Софья Максимовна, самозанятая (НПД); в проектах помогает Юсуф.',
       '- Офиса для приёма нет: всё обсуждаем в переписке и созвонах.',
       '- Смета и точный срок — в первый день. Сначала показываем макет: не понравился — расходимся, оплата не нужна.',
       '- Цена фиксируется письменно и не меняется, пока не меняется задача. Оплата по этапам.',
       '- После сдачи — 14 дней бесплатных правок по согласованному ТЗ. Домен, хостинг и исходники оформляются на заказчика.',
       '- Портфолио: 180+ работ с живыми демо на https://ysdprojects.space/. Отзывы клиентов — на Профи.ру, 60+ отзывов, средняя оценка 4,9.',
       '',
       '## Цены (минимальный заказ — 10 000 ₽)', '',
       '- Сайт-визитка или лендинг: 15 000 / 22 000 / 32 000 ₽ (Старт / Стандарт / Премиум), 1–2 дня',
       '- Сайт компании: 25 000 / 35 000 / 55 000 ₽, 3–5 дней',
       '- Интернет-магазин: 35 000 / 50 000 / 80 000 ₽, 5–7 дней',
       '- Квиз-сайт — от 15 000 ₽; сайт-каталог — от 25 000 ₽; личный кабинет — от 25 000 ₽',
       '- Telegram-бот, чат-бот, бот ВКонтакте или MAX — от 15 000 ₽, от 1 дня; ИИ-бот или ИИ-ассистент — от 25 000 ₽',
       '- Telegram Mini App — от 40 000 ₽; мобильное приложение — от 60 000 ₽; веб-приложение — от 45 000 ₽',
       '- Внедрение CRM — от 25 000 ₽; интеграции (amoCRM, Битрикс24, YCLIENTS, iiko, МойСклад и др.) — от 15 000 ₽',
       '- Настройка Яндекс Директа — от 15 000 ₽ (запуск за 3 дня), ведение — от 15 000 ₽ в месяц; таргет ВКонтакте — от 15 000 ₽',
       '- SEO-продвижение — от 25 000 ₽ в месяц; SEO-аудит — от 12 000 ₽; Яндекс Карты, Яндекс Бизнес, 2ГИС — от 10 000 ₽; Авито — от 12 000 ₽',
       '- Презентация — от 10 000 ₽; логотип — от 10 000 ₽; фирменный стиль — от 18 000 ₽; инфографика для маркетплейсов — от 10 000 ₽',
       '- Доработка сайта — от 10 000 ₽; поддержка сайта — от 10 000 ₽ в месяц',
       '- Платформа (Tilda, WordPress или код) цену не меняет. В любой сайт входят Яндекс Метрика с целями и базовое SEO.',
       '- Полный прайс на 200 услуг: %s#prices' % B,
       '', '## Услуги', '']
out += ['- [%s](%s%s.html)' % (n, B, s) for n, s in SERVICES if os.path.exists(s + '.html')]

out += ['', '## Сколько стоит', '']
out += ['- [%s](%s%s.html)' % (title(s), B, s) for s in sorted(f[:-5] for f in glob.glob('skolko-stoit-*.html'))]

out += ['', '## Сайты по отраслям', '']
out += ['- [%s](%s%s.html)' % (title(s), B, s) for s in sorted(f[:-5] for f in glob.glob('sayt-dlya-*.html'))]

out += ['', '## Статьи', '', '- [Все статьи](%sstati.html)' % B]
seen = set()
for a in ARTICLES:
    if a['slug'] in seen or not os.path.exists(a['slug'] + '.html'):
        continue
    seen.add(a['slug'])
    out.append('- [%s](%s%s.html)' % (a['h1'], B, a['slug']))
for s in ('lending-ili-sayt', 'tilda-ili-wordpress', 'sayt-ili-telegram-bot', 'sayt-ili-avito', 'frilanser-ili-studiya',
          'chto-vhodit-v-sozdanie-sayta', 'neyroset-dlya-sozdaniya-sayta', 'neyroset-dlya-prezentacii'):
    if os.path.exists(s + '.html') and s not in seen:
        out.append('- [%s](%s%s.html)' % (title(s), B, s))

out += ['', '## Контакты', '',
        '- Заявка на сайте: %s#brief' % B,
        '- Telegram: https://t.me/ysddev, бот для заявок: https://t.me/ysd_dev_bot',
        '- Почта: ysddev@yandex.ru',
        '- Телефон: +7 909 098-27-37',
        '- Профи.ру: https://profi.ru/profile/KhripunovaSM/ и https://profi.ru/profile/SherzodaYN/',
        '- Портфолио с живыми демо: https://ysdprojects.space/', '']
open('llms.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('llms.txt lines:', len(out))
