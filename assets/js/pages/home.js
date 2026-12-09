/* Postaw na Polskie — strona główna: kalkulator „ile zostaje”.
   Model: przesunięcie 10 pkt proc. (albo reszty do 100%) zakupów; różnica 79 gr − 25 gr = 0,54 zł z każdej złotówki (Grant Thornton 2019). */
(function () {
  'use strict';
  var d = document;
  var k = d.getElementById('kwota'), ks = d.getElementById('kwota-s'), u = d.getElementById('udzial'), uo = d.getElementById('udzial-o');
  if (!k || !ks || !u) return;
  var zl = function (n) { return Math.round(n).toLocaleString('pl-PL') + ' zł'; };
  function put(w, v) { d.querySelectorAll('[data-w="' + w + '"]').forEach(function (el) { el.textContent = v; }); }
  function licz() {
    var kw = Math.max(0, +k.value || 0), ud = +u.value, pp = Math.min(10, 100 - ud), x = kw * pp / 100;
    uo.textContent = ud + '%';
    put('pp', pp); put('x', zl(x)); put('z', zl(x * 12 * 0.54));
  }
  ks.addEventListener('input', function () { k.value = ks.value; licz(); });
  k.addEventListener('input', function () { ks.value = Math.min(10000, +k.value || 0); licz(); });
  u.addEventListener('input', licz);

  licz();
  // przyciski „pokaż na mapie” w historiach korzystają z mapa.js ([data-pokaz])
})();
