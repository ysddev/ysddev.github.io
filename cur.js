/* Цены в валюте страны посетителя.
   Наши рублёвые цены пересчитываются по рынку страны: база — цена лендинга «Старт» (15 000 ₽) в местной валюте,
   остальное — в той же пропорции. Заказ (от 10 000 ₽) не дешевле порога 8–10 тыс. ₽ по курсу ЦБ на 12.12.2026.
   Не трогаем: сравнение с конкурентами и цены домена/хостинга (это российские цены третьих лиц), отзывы. */
(function () {
  var M = { // страна: [валюта, цена лендинга «Старт», порог в местной валюте]
    RU: ['RUB', 15000, 10000], BY: ['BYN', 450, 370], KZ: ['KZT', 70000, 56000], UZ: ['UZS', 1500000, 1470000],
    TJ: ['TJS', 1100, 900], KG: ['KGS', 10000, 8500], AM: ['AMD', 50000, 43000], GE: ['GEL', 350, 310], AZ: ['AZN', 230, 205],
    TM: ['TMT', 450, 425], MN: ['MNT', 500000, 437000], MD: ['MDL', 4500, 2250], TR: ['TRY', 12000, 6200],
    IN: ['INR', 15000, 11200], CN: ['CNY', 1500, 810], JP: ['JPY', 55000, 19500], AE: ['AED', 1400, 444], IL: ['USD', 390, 121],
    US: ['USD', 390, 121], GB: ['GBP', 320, 94], EU: ['EUR', 390, 112], PL: ['PLN', 1290, 500], RS: ['RSD', 30000, 13200],
    RO: ['RON', 1300, 600]
  };
  var CM = { DE: 'EU', FR: 'EU', ES: 'EU', IT: 'EU', PT: 'EU', NL: 'EU', AT: 'EU', BE: 'EU', FI: 'EU', IE: 'EU', GR: 'EU', SK: 'EU',
    SI: 'EU', LV: 'EU', LT: 'EU', EE: 'EU', HR: 'EU', CY: 'EU', MT: 'EU', LU: 'EU' };
  var ORDER = ['RU', 'BY', 'KZ', 'UZ', 'TJ', 'KG', 'TM', 'AZ', 'AM', 'GE', 'MN', 'MD', 'TR', 'AE', 'IL', 'IN', 'CN', 'JP',
    'US', 'GB', 'EU', 'DE', 'FR', 'ES', 'IT', 'PT', 'PL', 'RS', 'RO'];
  var TZ = { 'Asia/Dushanbe': 'TJ', 'Asia/Tashkent': 'UZ', 'Asia/Samarkand': 'UZ', 'Asia/Almaty': 'KZ', 'Asia/Qostanay': 'KZ',
    'Asia/Aqtobe': 'KZ', 'Asia/Aqtau': 'KZ', 'Asia/Atyrau': 'KZ', 'Asia/Oral': 'KZ', 'Asia/Qyzylorda': 'KZ', 'Asia/Bishkek': 'KG',
    'Asia/Yerevan': 'AM', 'Asia/Tbilisi': 'GE', 'Asia/Baku': 'AZ', 'Asia/Ashgabat': 'TM', 'Asia/Ulaanbaatar': 'MN',
    'Europe/Chisinau': 'MD', 'Europe/Minsk': 'BY', 'Europe/Istanbul': 'TR', 'Asia/Kolkata': 'IN', 'Asia/Calcutta': 'IN',
    'Asia/Shanghai': 'CN', 'Asia/Tokyo': 'JP', 'Asia/Dubai': 'AE', 'Asia/Jerusalem': 'IL', 'Europe/London': 'GB',
    'Europe/Berlin': 'DE', 'Europe/Paris': 'FR', 'Europe/Madrid': 'ES', 'Europe/Rome': 'IT', 'Europe/Lisbon': 'PT',
    'Europe/Warsaw': 'PL', 'Europe/Belgrade': 'RS', 'Europe/Bucharest': 'RO' };
  var LDEF = { ru: 'RU', en: 'US', tg: 'TJ', uz: 'UZ', kk: 'KZ', ky: 'KG', az: 'AZ', hy: 'AM', ka: 'GE', tk: 'TM', mn: 'MN', tr: 'TR',
    de: 'DE', fr: 'FR', es: 'ES', it: 'IT', pt: 'PT', pl: 'PL', sr: 'RS', ro: 'RO', ar: 'AE', he: 'IL', zh: 'CN', ja: 'JP', hi: 'IN' };
  var UL = window.__UL || 'ru', D = window.__EN || {};
  var RUS = { _cty: 'Цены для страны:', _eu: 'Еврозона', _mo: '/мес', _h: '/ч' };
  var ENS = { _cty: 'Prices for:', _eu: 'Eurozone', _mo: '/mo', _h: '/h' };
  function t(k) { return UL === 'ru' ? RUS[k] : (D[k] || ENS[k]); }
  var FROM = D['~от '] || D['~from '] || 'from ';
  function sfx(s) {
    if (UL === 'ru') return s;
    return s.replace(/\/мес|\/mo(?![a-z])/g, t('_mo')).replace(/\/ч(?![а-я])|\/h(?![a-z])/g, t('_h'));
  }

  var K = 'ysd_country', c = null, tz = '';
  try { c = localStorage.getItem(K); } catch (e) {}
  try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (e) {}
  if (!c || !M[CM[c] || c]) {
    c = TZ[tz] || (/^Europe\/(Moscow|Kaliningrad|Samara|Volgograd|Saratov|Astrakhan|Ulyanovsk|Kirov|Simferopol)$/.test(tz) || /^Asia\/(Yekaterinburg|Omsk|Novosibirsk|Barnaul|Tomsk|Novokuznetsk|Krasnoyarsk|Irkutsk|Chita|Yakutsk|Khandyga|Vladivostok|Ust-Nera|Magadan|Sakhalin|Srednekolymsk|Kamchatka|Anadyr)$/.test(tz) ? 'RU' : null)
      || (UL !== 'ru' && /^Europe\//.test(tz) && !/Kyiv|Kiev|Uzhgorod|Zaporozhye/.test(tz) ? 'EU' : null)
      || (UL !== 'ru' && /^America\//.test(tz) ? 'US' : null) || LDEF[UL] || 'RU';
  }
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
  function cname(k) { if (k === 'EU') return t('_eu'); try { return names ? names.of(k) : k; } catch (e) { return k; } }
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
    MNT: '₮', BYN: 'Br', MDL: 'lei', RON: 'lei', RSD: UL === 'sr' ? 'din.' : 'RSD', TRY: '₺', INR: '₹', PLN: 'zł', AED: 'AED' };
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

  /* выбор страны — под описанием цен */
  function ui() {
    var host = document.querySelector('#prices [data-i="pr-l"]') || document.querySelector('#prices .lead');
    if (!host || document.getElementById('ctySel')) return;
    var box = document.createElement('label');
    box.className = 'cty r in';
    box.innerHTML = '<span></span><select id="ctySel"></select>';
    box.firstChild.textContent = t('_cty');
    var sel = box.lastChild;
    ORDER.forEach(function (k) {
      var o = document.createElement('option'); var mm = M[CM[k] || k];
      o.value = k; o.textContent = cname(k) + ' · ' + mm[0]; if (k === c) o.selected = true; sel.appendChild(o);
    });
    if (!M[c] && !CM[c]) sel.value = 'RU';
    sel.addEventListener('change', function () { c = sel.value; mark(); try { localStorage.setItem(K, c); } catch (e) {} apply(document.body); });
    host.parentNode.insertBefore(box, host.nextSibling);
  }
  var st = document.createElement('style');
  st.textContent = '.cty{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:14px 0 0;font-size:14px;color:var(--dim,#8a8a8a)}' +
    '.cty select{-webkit-appearance:none;appearance:none;background:#0d0d10 url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%2710%27 height=%276%27%3E%3Cpath d=%27M1 1l4 4 4-4%27 fill=%27none%27 stroke=%27%23fff%27 stroke-width=%271.5%27/%3E%3C/svg%3E") no-repeat right 14px center;color:#fff;border:1px solid var(--line,rgba(255,255,255,.14));border-radius:999px;padding:9px 36px 9px 16px;font:inherit;font-size:14px;max-width:100%}.cty select option{color:#000;background:#fff}';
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
