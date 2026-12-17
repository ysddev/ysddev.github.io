/* Цены в валюте страны посетителя.
   Наши рублёвые цены пересчитываются по рынку страны: база — цена лендинга «Старт» (15 000 ₽) в местной валюте,
   остальное — в той же пропорции. Заказ (от 10 000 ₽) не дешевле порога 8–10 тыс. ₽ по курсу ЦБ на 12.12.2026.
   Не трогаем: сравнение с конкурентами и цены домена/хостинга (это российские цены третьих лиц), отзывы. */
(function () {
  var M = { // страна: [валюта, цена лендинга «Старт», порог в местной валюте]; топ-10 (13.12.2026)
    RU: ['RUB', 15000, 10000], KZ: ['KZT', 70000, 56000], UZ: ['UZS', 1500000, 1470000], TJ: ['TJS', 1100, 900],
    KG: ['KGS', 10000, 8500], AM: ['AMD', 50000, 43000], AZ: ['AZN', 230, 205], TR: ['TRY', 12000, 6200],
    US: ['USD', 390, 121], EU: ['EUR', 390, 112]
  };
  var CM = { DE: 'EU', FR: 'EU', ES: 'EU', IT: 'EU', PT: 'EU', NL: 'EU', AT: 'EU', BE: 'EU', FI: 'EU', IE: 'EU', GR: 'EU', SK: 'EU',
    SI: 'EU', LV: 'EU', LT: 'EU', EE: 'EU', HR: 'EU', CY: 'EU', MT: 'EU', LU: 'EU' };
  var ORDER = ['RU', 'KZ', 'UZ', 'TJ', 'KG', 'AZ', 'AM', 'TR', 'US', 'EU'];
  var TZ = { 'Asia/Dushanbe': 'TJ', 'Asia/Tashkent': 'UZ', 'Asia/Samarkand': 'UZ', 'Asia/Almaty': 'KZ', 'Asia/Qostanay': 'KZ',
    'Asia/Aqtobe': 'KZ', 'Asia/Aqtau': 'KZ', 'Asia/Atyrau': 'KZ', 'Asia/Oral': 'KZ', 'Asia/Qyzylorda': 'KZ', 'Asia/Bishkek': 'KG',
    'Asia/Yerevan': 'AM', 'Asia/Baku': 'AZ', 'Europe/Istanbul': 'TR', 'Europe/Berlin': 'DE', 'Europe/Paris': 'FR',
    'Europe/Madrid': 'ES', 'Europe/Rome': 'IT', 'Europe/Lisbon': 'PT' };
  var LDEF = { ru: 'RU', en: 'US', tg: 'TJ', uz: 'UZ', kk: 'KZ', ky: 'KG', az: 'AZ', hy: 'AM', tr: 'TR', de: 'DE' };
  var UL = window.__UL || 'ru', D = window.__EN || {};
  var RUS = { _cty: 'Цены для страны:', _eu: 'Еврозона', _mo: 'мес', _h: 'ч' };
  var ENS = { _cty: 'Prices for:', _eu: 'Eurozone', _mo: 'mo', _h: 'h' };
  function t(k) { return UL === 'ru' ? RUS[k] : (D[k] || ENS[k]); }
  var FROM = D['~от '] || D['~from '] || 'from ';
  function sfx(s) {
    if (UL === 'ru') return s;
    // 17.12: без «/» в начале строк — Google принимал «/Monat», «/h» за адреса страниц и писал 404
    var sl = String.fromCharCode(47), unit = function (k) { var v = String(t(k) || ''); return v.charAt(0) === sl ? v : sl + v; };
    return s.replace(/\/мес|\/mo(?![a-z])/g, unit('_mo')).replace(/\/ч(?![а-я])|\/h(?![a-z])/g, unit('_h'));
  }

  // Страна = выбор в шапке (версия сайта): /kk/ — тенге, /uz/ — сумы и т. д. Отдельного выбора валюты нет.
  // Русская версия: страна по часовому поясу (Казахстан, Узбекистан…), иначе Россия. Английская: еврозона или США.
  var c = null, tz = '';
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  try { localStorage.removeItem('ysd_country'); } catch (e) {}
  if (UL === 'ru') c = TZ[tz] || 'RU';
  else if (UL === 'en') c = /^Europe\//.test(tz) && !/Moscow|Kyiv|Kiev|Minsk/.test(tz) ? 'EU' : 'US';
  else c = LDEF[UL] || (TZ[tz] || 'US');
  if (CM[c]) c = CM[c];
  if (!M[c]) c = UL === 'ru' || (window.__FB || 'ru') === 'ru' ? 'RU' : 'US';
  function mk() { return M[CM[c] || c]; }
  function mark() { window.YSD_CTY = c + ' (' + mk()[0] + ')'; }
  mark();

  var FB = window.__FB || 'ru';
  function loc(kind) { // язык для Intl: если браузер не знает язык страницы — русский или английский
    try { if ((kind === 'n' ? Intl.NumberFormat : Intl.DisplayNames).supportedLocalesOf([UL]).length) return UL; } catch (e) {}
    return FB === 'en' ? 'en' : 'ru';
  }
  var names = null;
  try { names = new Intl.DisplayNames([loc('d')], { type: 'region' }); } catch (e) {}
  var CN = { // названия стран там, где браузер не знает язык страницы: RU KZ UZ TJ KG AZ AM TR US EU
    tg: 'Русия,Қазоқистон,Ӯзбекистон,Тоҷикистон,Қирғизистон,Озарбойҷон,Арманистон,Туркия,ИМА,Минтақаи евро',
    uz: 'Rossiya,Qozogʻiston,Oʻzbekiston,Tojikiston,Qirgʻiziston,Ozarbayjon,Armaniston,Turkiya,AQSH,Yevrozona',
    kk: 'Ресей,Қазақстан,Өзбекстан,Тәжікстан,Қырғызстан,Әзербайжан,Армения,Түркия,АҚШ,Еуроаймақ',
    ky: 'Россия,Казакстан,Өзбекстан,Тажикстан,Кыргызстан,Азербайжан,Армения,Түркия,АКШ,Евроаймак',
    az: 'Rusiya,Qazaxıstan,Özbəkistan,Tacikistan,Qırğızıstan,Azərbaycan,Ermənistan,Türkiyə,ABŞ,Avrozona',
    hy: 'Ռուսաստան,Ղազախստան,Ուզբեկստան,Տաջիկստան,Ղրղզստան,Ադրբեջան,Հայաստան,Թուրքիա,ԱՄՆ,Եվրոգոտի' };
  var CNK = ['RU', 'KZ', 'UZ', 'TJ', 'KG', 'AZ', 'AM', 'TR', 'US', 'EU'];
  function cname(k) {
    if (CN[UL]) { var i = CNK.indexOf(k); if (i >= 0) return CN[UL].split(',')[i]; }
    if (k === 'EU') return t('_eu'); try { return names ? names.of(k) : k; } catch (e) { return k; } }
  function sym(cur) {
    try {
      var p = new Intl.NumberFormat(UL, { style: 'currency', currency: cur, currencyDisplay: 'narrowSymbol' }).formatToParts(1);
      for (var i = 0; i < p.length; i++) if (p[i].type === 'currency') return p[i].value;
    } catch (e) {}
    return cur;
  }
  function nice(v) {
    if (v < 100) return Math.max(1, Math.round(v));
    var p = Math.pow(10, Math.floor(Math.log(v) / Math.LN10) - 1);
    return Math.round(v / p) * p;
  }
  function conv(rub) {
    var m = mk(), v = rub * m[1] / 15000;
    v = nice(v);
    if (rub >= 10000 && v < m[2]) v = nice(m[2]);
    return v;
  }
  var CF = {};
  // где Intl пишет код валюты, ставим местное обозначение
  var SYM = { TJS: 'смн', UZS: UL === 'uz' ? 'soʻm' : 'сум', KGS: 'сом', KZT: '₸', TMT: 'manat', AZN: '₼', AMD: '֏', GEL: '₾',
    MNT: '₮', BYN: 'Br', MDL: 'lei', RON: 'lei', RSD: UL === 'sr' ? 'din.' : 'RSD', AED: 'AED' };
  function money(v, cur) {
    try {
      var L = FB === 'ru' ? 'ru-RU' : loc('n');
      CF[cur] = CF[cur] || new Intl.NumberFormat(L, { style: 'currency', currency: cur, currencyDisplay: SYM[cur] ? 'code' : 'narrowSymbol', maximumFractionDigits: 0, minimumFractionDigits: 0 });
      var o = CF[cur].format(v);
      return SYM[cur] ? o.replace(cur, SYM[cur]) : o;
    } catch (e) { return v + ' ' + cur; }
  }
  function num(s) { return +String(s).replace(/[^\d]/g, ''); }

  // число с разрядами (15 000) или число прямо перед ₽ / диапазоном с ₽ (600 ₽, 490–800 ₽)
  var NUM = /\d{1,3}(?:[   ,.]\d{3})+(?!\d)|\d+(?=\s*(?:₽|[–-]\s*\d[\d   ]*\s*₽))/g;
  var SKIP = 'script,style,.cmp,#reviews,[data-i="fa7"],noscript,select,option';
  var orig = new Map();

  function convertText(s, cur) {
    return s.replace(NUM, function (g) { return money(conv(num(g)), cur); }).replace(/\s*₽/g, '');
  }
  function eachText(root, fn) {
    if (root.nodeType === 3) { fn(root); return; }
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null), n, list = [];
    while ((n = w.nextNode())) list.push(n);
    list.forEach(fn);
  }
  function apply(root) {
    if (!root) return;
    var m = mk(), ru = m[0] === 'RUB';
    eachText(root, function (n) {
      var el = n.parentElement;
      if (!el || el.closest(SKIP) || el.closest('.sum')) return;
      var o = orig.has(n) ? orig.get(n) : n.nodeValue;
      if (o.indexOf('₽') < 0) return;
      if (!orig.has(n)) orig.set(n, o);
      var v = sfx(ru ? o : convertText(o, m[0]));
      if (n.nodeValue !== v) n.nodeValue = v;
    });
    var sums = root.querySelectorAll ? root.querySelectorAll('.sum') : [];
    if (root.matches && root.matches('.sum')) sums = [root];
    Array.prototype.forEach.call(sums, function (s) {
      if (s.closest(SKIP)) return;
      var b = s.querySelector('b'), i = s.querySelector('i');
      if (!b || !i) return;
      if (!b.dataset.rub) { b.dataset.rub = b.textContent; i.dataset.rub = i.textContent; }
      var bv = b.dataset.rub, iv = i.dataset.rub;
      if (!ru) {
        var sy = '';
        bv = bv.replace(NUM, function (g) {
          var o = money(conv(num(g)), m[0]), k = o.match(/^([\d\s\u00a0\u202f.,]+)(\D.*)$/);
          if (k) { sy = k[2].trim(); return k[1].trim(); } // число крупно, знак валюты мелко — как ₽ на русской странице
          return o;
        });
        iv = iv.replace('₽', sy);
      }
      if (UL !== 'ru') bv = bv.replace(/^от\s*/, FROM);
      iv = sfx(iv);
      if (b.textContent !== bv) b.textContent = bv;
      if (i.textContent !== iv) i.textContent = iv;
    });
  }

  /* страна цен — подпись под описанием цен; меняется выбором версии сайта в шапке */
  var CHG = { ru: 'сменить', en: 'change', tg: 'иваз кардан', uz: 'oʻzgartirish', kk: 'өзгерту', ky: 'өзгөртүү', az: 'dəyişmək',
    hy: 'փոխել', tr: 'değiştir', de: 'ändern' };
  function ui() {
    var host = document.querySelector('#prices [data-i="pr-l"]') || document.querySelector('#prices .lead');
    if (!host || document.getElementById('ctyNow')) return;
    var box = document.createElement('p');
    box.className = 'cty r in';
    box.id = 'ctyNow';
    var mm = mk();
    box.innerHTML = '<span></span><b></b><button type="button"></button>';
    box.children[0].textContent = t('_cty');
    box.children[1].textContent = cname(CM[c] ? CM[c] : c) + ' · ' + mm[0];
    var btn = box.children[2];
    btn.textContent = CHG[UL] || CHG.en;
    btn.addEventListener('click', function () {
      var lb = document.getElementById('langBtn');
      if (lb) { try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (e) {} setTimeout(function () { lb.click(); lb.focus(); }, 250); }
    });
    host.parentNode.insertBefore(box, host.nextSibling);
  }
  var st = document.createElement('style');
  st.textContent = '.cty{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:14px 0 0;font-size:14px;color:var(--dim,#8a8a8a)}' +
    '.cty b{color:#fff;font-weight:600}.cty button{background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}.cty button:hover{color:#fff}';
  document.head.appendChild(st);

  function start() {
    ui(); apply(document.body);
    try {
      new MutationObserver(function (ms) {
        ms.forEach(function (m) { m.addedNodes.forEach(function (n) { if (n.nodeType === 1 || n.nodeType === 3) apply(n); }); });
      }).observe(document.body, { childList: true, subtree: true });
    } catch (e) {}
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
