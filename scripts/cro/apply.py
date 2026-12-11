# -*- coding: utf-8 -*-
"""Заявки со страниц услуг (11.12.2026, владелец: «настрой максимально на клиентов»).

По Метрике за месяц: 798 визитов, 70 % — реклама, с неё уходят за 19–34 секунды; заявок с формы — 7.
Форма стояла только внизу страницы, отзывов на страницах услуг не было вовсе, на телефоне кнопка
«Получить смету» была ниже первого экрана и под плашкой cookie.

Что делает скрипт (можно запускать повторно — готовое не трогает):
  1. страницы услуг и «Сайт для …» (hero svc + facts + форма): короткая форма заявки справа от заголовка
     на широком экране, строка «4,9 · 60+ отзывов», блок из трёх настоящих отзывов с Профи.ру по теме
     страницы, ссылка «Отзывы» в шапке ведёт к ним, а не на главную;
  2. на телефоне кнопки заявки стоят сразу под описанием, а не после плашек с цифрами;
  3. все страницы: плашка cookie на телефоне вдвое ниже.

Отзывы берутся из REVIEWS в index.html (их обновляет scripts/sync-reviews.mjs) — тексты не правятся.
Новые страницы «Сайт для …» собираются из sayt-dlya-detejlinga.html и получают всё это сами.

python3 scripts/cro/apply.py
"""
import html, os, re, sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

# ---------- отзывы: (имя, дата) → отзыв из index.html ----------
IDX = open('index.html', encoding='utf-8').read()
_a = IDX.find('var REVIEWS = [')
_b = IDX.find('];', _a)
REV = {}
for m in re.finditer(r'\{n:"((?:[^"\\]|\\.)*)", w:"((?:[^"\\]|\\.)*)"(?:, we:"(?:[^"\\]|\\.)*")?(?:, p:"((?:[^"\\]|\\.)*)")?'
                     r'(?:, d:"((?:[^"\\]|\\.)*)")?(?:, de:"(?:[^"\\]|\\.)*")?, r:(\d)(?:, m:"([^"]*)")?(?:, s:"(\w)")?, t:"((?:[^"\\]|\\.)*)"',
                     IDX[_a:_b]):
    n, w, p, d, r, mark, who, t = m.groups()
    un = lambda x: (x or '').replace('\\"', '"').replace("\\'", "'").replace('\\\\', '\\')
    REV[(un(n), un(d))] = dict(n=un(n), w=un(w), p=un(p), d=un(d), r=int(r), m=mark or '', t=un(t))

PICK = {
    'prez': [('Татьяна', '20 октября 2026'), ('Андрей', '11 сентября 2026'), ('Ирина', '24 октября 2026')],
    'bot': [('Мария', '30 октября 2026'), ('Алисия', '25 августа 2026'), ('Ольга', '26 ноября 2026')],
    'shop': [('Ruslan', '7 сентября 2026'), ('Ольга', '14 ноября 2026'), ('Саид', '5 сентября 2026')],
    'lending': [('Гайк', '30 ноября 2026'), ('Никита', '21 сентября 2026'), ('Юлия', '29 сентября 2026')],
    'vizitka': [('Вера', '30 ноября 2026'), ('Эля', '26 сентября 2026'), ('Екатерина', '15 сентября 2026')],
    'corp': [('Дарья', '16 сентября 2026'), ('Гайк', '30 ноября 2026'), ('Амалия', '16 ноября 2026')],
    'tilda': [('Эля', '26 сентября 2026'), ('Юлия', '29 сентября 2026'), ('Дарья', '16 сентября 2026')],
    'wp': [('Анна', '10 октября 2026'), ('Никита', '21 сентября 2026'), ('Максим Шафирлв', '1 сентября 2026')],
    'fix': [('Елена', '18 октября 2026'), ('Анна', '23 ноября 2026'), ('Дмитрий', '25 августа 2026')],
    'promo': [('Татьяна', '24 ноября 2026'), ('Гайк', '30 ноября 2026'), ('Вера', '30 ноября 2026')],
    'site': [('Гайк', '30 ноября 2026'), ('Вера', '30 ноября 2026'), ('Ольга', '14 ноября 2026')],
}
ABOUT = {'prez': 'о презентациях', 'bot': 'о ботах', 'shop': 'об интернет-магазинах', 'lending': 'о лендингах',
         'vizitka': 'о сайтах-визитках', 'corp': 'о сайтах компаний', 'tilda': 'о сайтах на Tilda', 'wp': 'о сайтах на WordPress',
         'fix': 'о доработке сайтов', 'promo': 'о работе с нами', 'site': 'о сайтах'}


def kind(f):
    if re.search(r'prezentac|pitch-deck', f): return 'prez'
    if re.search(r'bot|telegram', f): return 'bot'
    if re.search(r'magazin|katalog', f): return 'shop'
    if 'lending' in f: return 'lending'
    if 'vizitka' in f: return 'vizitka'
    if 'korporativ' in f: return 'corp'
    if re.search(r'tild', f): return 'tilda'
    if 'wordpress' in f: return 'wp'
    if re.search(r'dorabotka|redizayn', f): return 'fix'
    if re.search(r'yandex-direct|seo', f): return 'promo'
    return 'site'


def money(p):
    """Сумму заказа показываем, только если она не ниже нынешнего минимума прайса (15 000 ₽)."""
    n = int(re.sub(r'\D', '', p) or 0)
    return p if n >= 15000 else ''


def figure(r):
    stars = '<span>★</span>' * r['r'] + '<span class="off">★</span>' * (5 - r['r'])
    mark = '<b class="plus">%s</b>' % r['m'] if r['m'] else ''
    label = 'Оценка %s на Профи.ру' % (r['m'] or r['r'])
    amt = ' · '.join(x for x in (('заказ на ' + money(r['p'])) if money(r['p']) else '', r['d']) if x)
    return ('<figure><div class="stars" aria-label="%s">%s%s</div><blockquote>«%s»</blockquote>'
            '<figcaption><b>%s</b> — %s<span class="amt">%s</span></figcaption></figure>'
            % (label, stars, mark, html.escape(r['t'], quote=False), html.escape(r['n']), html.escape(r['w']), amt))


def reviews(f):
    k = kind(f)
    figs = ''.join(figure(REV[key]) for key in PICK[k])
    return ('<!--cro:rev--><section id="reviews"><div class="wrap"><p class="eyebrow r">Отзывы</p><h2 class="r">Что говорят<br>клиенты</h2>'
            '<p class="lead r">60+ отзывов на Профи.ру, средняя оценка 4,9 из 5. Здесь три из них — %s; остальные — '
            '<a class="lk" href="/#reviews">на главной</a>.</p><div class="rev srv r">%s</div>'
            '<p class="src r">Источники: Софья на Профи.ру, <a href="https://profi.ru/profile/SherzodaYN/" target="_blank" rel="noopener">Юсуф на Профи.ру</a></p>'
            '</div></section><!--/cro:rev-->' % (ABOUT[k], figs))


RATE = ('<!--cro:rate--><p class="rate"><a href="#reviews"><span class="st" aria-hidden="true">★★★★★</span><b>4,9</b>'
        '<span>60+ отзывов на Профи.ру</span></a></p><!--/cro:rate-->')

HQ = ('<!--cro:hq--><form class="hq" id="hq" onsubmit="return false" aria-label="Быстрая заявка"><b class="hq-t">Узнайте цену и срок</b>'
      '<p class="hq-s">Оставьте контакт — ответим в течение 5 минут, уточним задачу и назовём точную цену. Оценка бесплатная.</p>'
      '<input id="hqC" type="text" placeholder="Телефон, Telegram или почта" autocomplete="on" aria-label="Куда ответить">'
      '<small class="cerr" id="hqE" hidden>Напишите, как с вами связаться: телефон, почта или Telegram.</small>'
      '<textarea id="hqD" rows="2" placeholder="Что нужно сделать" aria-label="Что нужно сделать — можно в двух словах"></textarea>'
      '<label class="agree"><input type="checkbox" id="hqA"><span>Даю <a class="lk" href="/soglasie.html" target="_blank">согласие на обработку персональных данных</a></span></label>'
      '<button class="btn" id="hqS" type="button"><span>Получить смету</span></button>'
      '<p class="hint" id="hqH">Отвечаем круглосуточно. Как обрабатываются данные — в <a class="lk" href="/privacy.html" target="_blank">политике</a>.</p>'
      '<div class="done"><div class="tick">✓</div><b>Заявка отправлена</b><p>Уже видим её. Свяжемся с вами в течение 5 минут — по контакту, который вы оставили.</p></div>'
      '</form><!--/cro:hq-->')

CSS_SVC = '''<style id="cro-svc">
/* 11.12 владелец: «настрой максимально на клиентов». Короткая форма в первом экране, отзывы на странице услуги,
   на телефоне кнопки заявки сразу под описанием. Разметку hero не трогаем: её ищут scripts/niche/build.py и blog/build.py */
.rate{margin:22px 0 0;font-size:14px;line-height:1.3}
.rate a{display:inline-flex;align-items:center;gap:10px;color:var(--dim);min-height:32px}
.rate a:hover span:last-child{color:#fff}
.rate .st{color:#fff;letter-spacing:2px;font-size:13px}
.rate b{color:#fff;font-weight:700}
.rate span:last-child{border-bottom:1px solid var(--line)}
.hq{display:none}
.agree input{padding:0}
.rev.srv{grid-auto-rows:auto;align-items:start}
.rev.srv figure{min-height:0}
.rev.srv blockquote{display:block;-webkit-line-clamp:unset;overflow:visible}
@media(min-width:1024px){
.hero.svc>.wrap:has(>.hq){display:grid;grid-template-columns:minmax(0,1fr) minmax(330px,390px);grid-template-rows:repeat(7,auto) 1fr;column-gap:clamp(28px,4vw,56px)}
.hero.svc>.wrap:has(>.hq)>h1{font-size:clamp(32px,3.8vw,54px)}
.hero.svc>.wrap:has(>.hq)>*{grid-column:1}
.hero.svc>.wrap:has(>.hq)>.hq{grid-column:2;grid-row:1/-1;align-self:start;margin-top:44px}
.hq{display:grid;gap:14px;border:1px solid rgba(255,255,255,.2);border-radius:20px;background:rgba(255,255,255,.05);padding:26px 26px 22px}
.hq-t{font-size:23px;font-weight:700;letter-spacing:-.02em;line-height:1.15}
.hq-s{margin:-6px 0 2px;color:var(--dim);font-size:14px;line-height:1.5}
.hq textarea{min-height:0;height:84px;resize:none}
.hq .cerr{margin-top:-6px}
.hq .btn{justify-content:center;width:100%}
.hq .hint{text-align:center}
.hq.ok>*{display:none}
.hq.ok>.done{display:block}
}
@media(max-width:720px){
.hero.svc>.wrap:has(>.facts){display:flex;flex-direction:column}
.hero.svc>.wrap:has(>.facts)>.cta{order:1;margin-top:24px}
.hero.svc>.wrap:has(>.facts)>.rate{order:2;margin-top:14px}
.hero.svc>.wrap:has(>.facts)>.facts{order:3;margin-top:22px}
.hero.svc>.wrap:has(>.facts)>.upd{order:4}
}
</style>'''

CSS_CC = '''<style id="cro-cc">
/* 11.12: на телефоне плашка cookie занимала пятую часть экрана и закрывала кнопку заявки — теперь короткая */
@media(max-width:620px){.cc{gap:9px;padding:11px 14px calc(11px + env(safe-area-inset-bottom))}.cc p{font-size:12px;line-height:1.45}.cc .cc-x{display:none}.ccb button{padding:8px 12px}}
</style>'''

JS_HQ = '''<script id="cro-hq">
(function(){
  var f = document.getElementById("hq"); if(!f) return;
  var c = document.getElementById("hqC"), d = document.getElementById("hqD"), a = document.getElementById("hqA"),
      b = document.getElementById("hqS"), h = document.getElementById("hqH"), e = document.getElementById("hqE"), h0 = h.innerHTML;
  function ok(v){ return String(v || "").replace(/\\s/g, "").length >= 4; }
  c.addEventListener("input", function(){ if(ok(c.value)){ e.hidden = true; c.removeAttribute("aria-invalid"); } });
  a.addEventListener("change", function(){ if(a.checked){ a.parentNode.classList.remove("need"); h.innerHTML = h0; } });
  function post(u, x){
    var o = {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(x)}, k = window.AbortController ? new AbortController() : null;
    if(k){ o.signal = k.signal; setTimeout(function(){ k.abort(); }, 9000); }
    return fetch(u, o).then(function(r){ return r.ok ? r.json() : {ok:false}; }).catch(function(){ return {ok:false}; });
  }
  b.addEventListener("click", function(){
    if(b.disabled) return;
    if(!ok(c.value)){ e.hidden = false; c.setAttribute("aria-invalid", "true"); c.focus(); return; }
    if(!a.checked){ a.parentNode.classList.add("need"); h.textContent = "Отметьте согласие на обработку данных — без него заявку принять нельзя."; a.focus(); return; }
    var h1 = document.querySelector("h1"), pt = h1 ? h1.textContent.replace(/\\s+/g, " ").trim() : document.title,
        task = d.value.trim() || ("не написали, короткая форма на странице «" + pt + "»"), ct = c.value.trim(),
        x = {text:"Имя: не указано\\nКонтакт: " + ct + "\\nОписание: " + task, name:"", contact:ct, details:task, page:location.pathname,
             ptitle:(document.title || "").split(" — ")[0].slice(0, 120), consent:true};
    b.disabled = true; h.textContent = "Отправляю…";
    post("https://app.ysdprojects.space/site-lead", x).then(function(j){
      if(j && j.ok === true) return j;
      x.quiet = false; return post("https://functions.yandexcloud.net/d4e4uknrrn8stvorhfin", x);
    }).then(function(j){
      if(!j || j.ok !== true) throw 0;
      f.classList.add("ok");
      if(window.ym) try { ym(112490537, "reachGoal", "zayavka_hero"); } catch(_){}
    }).catch(function(){
      b.disabled = false;
      h.textContent = "Не получилось отправить. Позвоните +7 909 098-27-37 или напишите на ysddev@yandex.ru — ответим сразу.";
    });
  });
})();
</script>'''

CC_OLD = ('Сайт использует cookie и Яндекс Метрику, чтобы видеть, какие страницы полезны. Рекламных cookie нет — от Метрики можно отказаться. '
          '<a class="lk" href="/privacy.html#cookie">Подробнее</a>')
CC_NEW = ('Сайт использует cookie и Яндекс Метрику<span class="cc-x">, чтобы видеть, какие страницы полезны. Рекламных cookie нет — от Метрики '
          'можно отказаться</span>. <a class="lk" href="/privacy.html#cookie">Подробнее</a>')


def strip(s):
    """Убрать всё, что скрипт ставил раньше (кроме блока отзывов — он пересобирается на месте): так правка
    вёрстки или стилей в этом файле доезжает до уже обработанных страниц."""
    s = re.sub(r'<style id="cro-(?:svc|cc)">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<script id="cro-hq">.*?</script>', '', s, flags=re.S)
    s = re.sub(r'<!--cro:(rate|hq)-->.*?<!--/cro:\1-->', '', s, flags=re.S)
    return s


def patch(f, s):
    o = s
    s = strip(s)
    # --- все страницы: плашка cookie ---
    if 'id="cc"' in s:
        s = s.replace('</head>', CSS_CC + '</head>', 1)
        s = s.replace(CC_OLD, CC_NEW)
    # --- страницы услуг ---
    svc = 'class="hero svc"' in s and 'class="facts"' in s and 'id="form"' in s and 'class="upd"' in s
    if svc:
        s = s.replace('</head>', CSS_SVC + '</head>', 1)
        i = s.find('<section class="hero svc">'); j = s.find('</section>', i)
        hero = s[i:j]
        assert hero.endswith('</div></div>'), f
        s = s[:i] + hero[:-6] + RATE + HQ + '</div>' + s[j:]
        if '<!--cro:rev-->' in s:  # отзывы могли обновиться на главной — блок пересобираем
            s = re.sub(r'<!--cro:rev-->.*?<!--/cro:rev-->', lambda m: reviews(f), s, count=1, flags=re.S)
        else:
            w = s.find('<section id="works">')
            if w >= 0:
                at = s.find('</section>', w) + len('</section>')
            else:
                at = s.find('<section id="price"')
            assert at > 0, f
            s = s[:at] + reviews(f) + s[at:]
        a = s.find('<header'); b = s.find('</header>')
        s = s[:a] + s[a:b].replace('<a href="/#reviews">Отзывы</a>', '<a href="#reviews">Отзывы</a>') + s[b:]
        s = s.replace('</body>', JS_HQ + '</body>', 1)
    return s, s != o


def main():
    n = 0
    for f in sorted(os.listdir('.')):
        if not f.endswith('.html') or f.startswith(('yandex_', 'google')):
            continue
        s = open(f, encoding='utf-8').read()
        t, ch = patch(f, s)
        if ch:
            open(f, 'w', encoding='utf-8').write(t); n += 1
    print('обновлено страниц:', n)


if __name__ == '__main__':
    main()
