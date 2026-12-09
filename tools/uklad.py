"""Postaw na Polskie v2-C: podmienia wspólne fragmenty (head, nagłówek, menu, stopka) na wszystkich stronach.

Użycie (z katalogu projektu):  python tools/uklad.py
Idempotentne: można uruchamiać wielokrotnie. Prefiks względny {R} liczony z głębokości pliku
(404.html używa <base>, więc dostaje R = "").
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POMIN = {'dist', '_proto', 'propozycje', '_brief', '_research', 'tools', '.git', 'assets', 'data', 'node_modules', '_gate'}

SKROTY = [
    ('katalog/index.html', 'Mapa firm'),
    ('dlaczego/index.html', 'Dowody'),
    ('jak-rozpoznac/index.html', 'Jak rozpoznać'),
    ('manifest/index.html', 'Manifest'),
    ('dla-firm/index.html', 'Dla firm'),
]
MENU = [
    ('index.html', 'Start'),
    ('katalog/index.html', 'Mapa firm z Polski'),
    ('dlaczego/index.html', 'Dlaczego to działa'),
    ('jak-rozpoznac/index.html', 'Jak rozpoznać polski produkt'),
    ('manifest/index.html', 'Manifest'),
    ('zglos-firme/index.html', 'Zgłoś firmę'),
    ('deklaracja/index.html', 'Podpisz deklarację'),
    ('dla-firm/index.html', 'Dla firm'),
    ('dolacz/index.html', 'Ambasadorzy i partnerzy'),
    ('media/index.html', 'Dla mediów'),
    ('kontakt/index.html', 'Kontakt'),
]

HEAD_MOTYW = ('<script>try{var t=localStorage.getItem(\'pnp-theme\');'
              'if(t)document.documentElement.dataset.theme=t}catch(e){}</script>')


def naglowek(R):
    skroty = '\n'.join('      <a href="%s%s">%s</a>' % (R, h, t) for h, t in SKROTY)
    menu = '\n'.join('        <li><a href="%s%s">%s</a></li>' % (R, h, t) for h, t in MENU)
    return f'''<a class="skip" href="#tresc">Przejdź do treści</a>
<header class="naglowek">
  <div class="wrap">
    <a class="znak" href="{R}index.html" aria-label="Postaw na Polskie, strona główna"><span class="znak__pin" aria-hidden="true"></span>Postaw na Polskie</a>
    <nav class="naglowek__nav" aria-label="Skróty">
{skroty}
    </nav>
    <div class="naglowek__akcje">
      <a class="cta" href="{R}deklaracja/index.html">Podpisz deklarację</a>
      <button class="motyw" type="button" data-motyw aria-label="Przełącz motyw jasny lub ciemny"><span aria-hidden="true"></span></button>
      <button class="menu-btn" type="button" data-menu-open aria-haspopup="dialog" aria-expanded="false" aria-controls="menu">Menu</button>
    </div>
  </div>
</header>
<dialog class="menu" id="menu" aria-label="Menu">
  <div class="menu__in">
    <button class="menu-btn menu__zamknij" type="button" data-menu-close>Zamknij</button>
    <nav aria-label="Główna">
      <ol>
{menu}
      </ol>
    </nav>
  </div>
</dialog>'''


def stopka(R):
    return f'''<footer class="stopka">
  <div class="wrap">
    <div class="stopka__siatka">
      <div>
        <h2>Metryczka kampanii</h2>
        <dl class="wiersze">
          <div class="wiersz"><dt>Nazwa</dt><dd>Postaw na Polskie</dd></div>
          <div class="wiersz"><dt>Rodzaj</dt><dd>Kampania społeczna</dd></div>
          <div class="wiersz"><dt>Organizator</dt><dd><span class="do-uzupelnienia">[WYPEŁNIA KLIENT: nazwa, KRS/NIP, adres]</span></dd></div>
          <div class="wiersz"><dt>Kontakt</dt><dd><span class="do-uzupelnienia">[WYPEŁNIA KLIENT: e-mail]</span></dd></div>
        </dl>
      </div>
      <nav aria-label="Kampania">
        <h2>Kampania</h2>
        <ul>
          <li><a href="{R}manifest/index.html">Manifest</a></li>
          <li><a href="{R}dlaczego/index.html">Dowody</a></li>
          <li><a href="{R}katalog/index.html">Mapa firm</a></li>
          <li><a href="{R}zasady-katalogu/index.html">Zasady katalogu</a></li>
          <li><a href="{R}zglos-firme/index.html">Zgłoś firmę</a></li>
          <li><a href="{R}dla-firm/index.html">Dla firm</a></li>
          <li><a href="{R}media/index.html">Media</a></li>
          <li><a href="{R}kontakt/index.html">Kontakt</a></li>
        </ul>
      </nav>
      <nav aria-label="Informacje prawne">
        <h2>Informacje</h2>
        <ul>
          <li><a href="{R}regulamin/index.html">Regulamin</a></li>
          <li><a href="{R}prywatnosc/index.html">Prywatność i cookies</a></li>
          <li><a href="{R}dostepnosc/index.html">Dostępność</a></li>
        </ul>
      </nav>
    </div>
    <p class="stopka__deklaracja">Postaw na Polskie to kampania społeczna. Nie jest związana z żadną partią. Nie przyjmuje opłat za wpisy do katalogu. <span class="do-uzupelnienia">[WYPEŁNIA KLIENT: potwierdzić]</span></p>
    <div class="stopka__dol">
      <p class="stopka__zdjecia">Zdjęcia: Wikimedia Commons, licencje CC0 i CC BY (autor i licencja w podpisie każdego zdjęcia). Mapa: Natural Earth, domena publiczna.</p>
      <p class="footer-copy">© <span id="year">2026</span> Copyright by <a href="https://www.pflgroup.pl" target="_blank" rel="noopener">PFL Group</a>. Wszelkie prawa zastrzeżone.</p>
    </div>
  </div>
</footer>'''


def popraw_head(t, R):
    t = re.sub(r'<meta name="theme-color"[^>]*>(\s*<meta name="theme-color"[^>]*>)?',
               '<meta name="theme-color" content="#fcfbf7" media="(prefers-color-scheme: light)">\n'
               '<meta name="theme-color" content="#141816" media="(prefers-color-scheme: dark)">', t, count=1)
    t = re.sub(r'<link rel="preload" href="[^"]*fonts/[^"]*\.woff2"[^>]*>',
               '<link rel="preload" href="%sassets/fonts/bricolage-grotesque-normal-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
               '<link rel="preload" href="%sassets/fonts/atkinson-hyperlegible-next-normal-latin.woff2" as="font" type="font/woff2" crossorigin>' % (R, R),
               t, count=1)
    # usuń zduplikowany preload atkinson (idempotencja)
    t = re.sub(r'(<link rel="preload" href="[^"]*atkinson[^"]*"[^>]*>\n)(?:<link rel="preload" href="[^"]*atkinson[^"]*"[^>]*>\n)+', r'\1', t)
    if 'pnp-theme' not in t:
        t = t.replace('</head>', HEAD_MOTYW + '\n</head>', 1)
    return t


def main():
    n = 0
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in POMIN]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, ROOT).replace('\\', '/')
            R = '' if rel == '404.html' else '../' * rel.count('/')
            t = open(p, encoding='utf-8').read()
            t2 = re.sub(r'<a class="skip".*?</dialog>', lambda m: naglowek(R), t, count=1, flags=re.S)
            t2 = re.sub(r'<footer class="stopka">.*?</footer>', lambda m: stopka(R), t2, count=1, flags=re.S)
            t2 = popraw_head(t2, R)
            if t2 != t:
                open(p, 'w', encoding='utf-8', newline='\n').write(t2)
                n += 1
                print('zmieniono', rel)
    print('razem', n)


if __name__ == '__main__':
    main()
