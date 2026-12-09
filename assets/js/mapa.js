/* Postaw na Polskie — „Mapa adresów”: pinezka (klik / Enter / Spacja / strzałki) → karta firmy z metryczką i źródłami.
   Dane: <script id="firmy" type="application/json"> generowany przez tools/mapa.py z data/marki.json.
   Przyciski [data-pokaz] (lista pod mapą) zaznaczają firmę i przewijają do mapy. Reduced motion = podmiana bez animacji. */
(function () {
  'use strict';
  var d = document;
  var dane = d.getElementById('firmy');
  var karta = d.getElementById('karta');
  if (!dane || !karta) return;
  var firmy = JSON.parse(dane.textContent), byId = {};
  firmy.forEach(function (f) { byId[f.id] = f; });
  var cichy = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var piny = Array.prototype.slice.call(d.querySelectorAll('.pin'));
  // kolejność klawiatury: z zachodu na wschód, potem z północy na południe
  piny.sort(function (a, b) { return (+a.dataset.x - +b.dataset.x) || (+a.dataset.y - +b.dataset.y); });
  var przyciski = d.querySelectorAll('[data-pokaz]');
  var obecny = null;

  function link(a, url, nazwa) {
    if (!a) return;
    if (url) { a.href = url; a.textContent = nazwa || url; a.parentNode.hidden = false; }
    else { a.parentNode.hidden = true; }
  }

  function wypelnij(f) {
    karta.querySelectorAll('[data-k]').forEach(function (el) { el.textContent = f[el.dataset.k] || ''; });
    link(karta.querySelector('[data-zr="siedziba"]'), f.siedziba_url, f.siedziba_zr);
    link(karta.querySelector('[data-zr="kapital"]'), f.kapital_url, f.kapital_zr);
    link(karta.querySelector('[data-zr="fakt"]'), f.fakt_url, f.fakt_zr);
    var w = karta.querySelector('[data-wiecej]');
    if (w) w.href = w.dataset.wiecej + encodeURIComponent(f.id);
    karta.classList.remove('zmiana');
  }

  function pokaz(id, fokus) {
    var f = byId[id];
    if (!f || id === obecny) { if (fokus) ustawFokus(id); return; }
    obecny = id;
    piny.forEach(function (p) {
      var on = p.dataset.id === id;
      p.classList.toggle('on', on);
      p.setAttribute('aria-pressed', on ? 'true' : 'false');
      p.setAttribute('tabindex', on ? '0' : '-1');
      if (on) p.parentNode.appendChild(p); // aktywna pinezka na wierzchu
    });
    przyciski.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.pokaz === id ? 'true' : 'false'); });
    if (cichy) wypelnij(f);
    else { karta.classList.add('zmiana'); setTimeout(function () { wypelnij(f); }, 150); }
    if (fokus) ustawFokus(id);
  }
  function ustawFokus(id) {
    var p = piny.filter(function (x) { return x.dataset.id === id; })[0];
    if (p) p.focus();
  }

  piny.forEach(function (p, i) {
    p.addEventListener('click', function () { pokaz(p.dataset.id); });
    p.addEventListener('keydown', function (e) {
      var k = e.key, j = piny.indexOf(p);
      if (k === 'Enter' || k === ' ') { e.preventDefault(); pokaz(p.dataset.id); return; }
      var n = null;
      if (k === 'ArrowRight' || k === 'ArrowDown') n = piny[(j + 1) % piny.length];
      else if (k === 'ArrowLeft' || k === 'ArrowUp') n = piny[(j - 1 + piny.length) % piny.length];
      else if (k === 'Home') n = piny[0];
      else if (k === 'End') n = piny[piny.length - 1];
      if (n) { e.preventDefault(); pokaz(n.dataset.id, true); }
    });
  });
  przyciski.forEach(function (b) {
    b.addEventListener('click', function () {
      pokaz(b.dataset.pokaz);
      var m = d.getElementById('mapa');
      var r = m && m.getBoundingClientRect();
      if (r && (r.top < 0 || r.bottom > innerHeight)) {
        m.scrollIntoView({ behavior: cichy ? 'auto' : 'smooth', block: 'start' });
      }
    });
  });

  // start: firma z adresu (#firma-slug) albo pierwsza z danych
  var start = (location.hash.match(/^#firma-(.+)$/) || [])[1];
  obecny = null;
  var pierwsza = byId[start] ? start : firmy[0].id;
  cichy = true; pokaz(pierwsza); cichy = matchMedia('(prefers-reduced-motion: reduce)').matches;
})();
