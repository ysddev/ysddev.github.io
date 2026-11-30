# Статьи ysddev.com

- `articles.py` — гайды (список `ARTICLES`): slug, title, h1, desc, lead, short, cta, body (HTML), faq, date (YYYY-MM-DD).
- `python3 scripts/blog/build.py` — собирает страницы гайдов по шаблону `sayt-ili-telegram-bot.html`, раздел `/stati.html`, ссылки «Другие статьи» на всех статьях и `sitemap.xml`.
- Новую статью добавлять в конец `ARTICLES`; цены — только из прайса на главной (`var PRICES`), без выдуманных цифр, кейсов и отзывов.
