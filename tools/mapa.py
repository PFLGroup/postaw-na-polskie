"""Postaw na Polskie v2-C: generuje „Mapę adresów” z data/marki.json.

Użycie (z katalogu projektu):  python tools/mapa.py
Wstawia między znaczniki w plikach HTML:
  <!-- MAPA:START --> … <!-- MAPA:END -->      kropki + pinezki (SVG)
  <!-- FIRMY:START --> … <!-- FIRMY:END -->    <script id="firmy" type="application/json">
  <!-- LISTA:START --> … <!-- LISTA:END -->    przyciski listy pod mapą (opcjonalnie)
  <span data-liczba-firm>N</span>              liczba firm na mapie
Na mapę trafia firma z `na_mapie: true` (siedziba i kapitał potwierdzone źródłem).
Współrzędne miast: ogólnodostępne dane geograficzne (tabela MIASTA). Rzut: równoodległościowy z cos(52°),
dopasowany do siatki kropek Natural Earth z prototypu (propozycje/v2-c).
"""
import html
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLIKI = ['index.html', 'katalog/index.html']

# (szer., dł.) siedzib — miasto: współrzędne centrum miejscowości
MIASTA = {
    'Wadowice': (49.8833, 19.4931), 'Wysokie Mazowieckie': (52.9167, 22.5167), 'Grajewo': (53.6475, 22.4550),
    'Warszawa': (52.2297, 21.0122), 'Gdańsk': (54.3520, 18.6466), 'Piaseczno': (52.0814, 21.0239),
    'Polkowice': (51.5036, 16.0728), 'Palmiry': (52.3700, 20.7900), 'Wronki': (52.7099, 16.3800),
    'Nowy Sącz': (49.6249, 20.6915), 'Bytów': (54.1706, 17.4918), 'Wrocław': (51.1079, 17.0385),
    'Krosno': (49.6889, 21.7706), 'Poznań': (52.4064, 16.9252), 'Krotoszyn': (51.6970, 17.4372),
    'Płock': (52.5468, 19.7064), 'Bydgoszcz': (53.1235, 18.0084), 'Biłgoraj': (50.5413, 22.7222),
    'Łódź': (51.7592, 19.4560), 'Ustroń': (49.7217, 18.8106), 'Wielogłowy': (49.6590, 20.6870),
    'Toruń': (53.0138, 18.5984), 'Bolesławiec': (51.2645, 15.5697), 'Kraków': (50.0647, 19.9450),
    'Starogard Gdański': (53.9640, 18.5260), 'Lublin': (51.2465, 22.5684), 'Kęty': (49.8833, 19.2167),
    'Lubzina': (50.0560, 21.5280), 'Sanok': (49.5557, 22.2050), 'Swarzędz': (52.4122, 17.0767),
    'Mszczonów': (51.9747, 20.5208), 'Trzebnica': (51.3105, 17.0627), 'Czosnów': (52.3800, 20.7200),
    'Pieńków': (52.3920, 20.7440), 'Ostrów Wielkopolski': (51.6550, 17.8060), 'Kielce': (50.8661, 20.6286),
    'Katowice': (50.2649, 19.0238), 'Rzeszów': (50.0412, 21.9991), 'Białystok': (53.1325, 23.1688),
    'Olsztyn': (53.7784, 20.4801), 'Szczecin': (53.4285, 14.5528), 'Gdynia': (54.5189, 18.5305),
    'Opole': (50.6751, 17.9213), 'Zielona Góra': (51.9356, 15.5062), 'Gorzów Wielkopolski': (52.7368, 15.2288),
    'Tarnów': (50.0121, 20.9858), 'Bielsko-Biała': (49.8224, 19.0444), 'Ćmielów': (50.8900, 21.5130),
    'Krzeszowice': (50.1370, 19.6320), 'Jasło': (49.7455, 21.4718), 'Radom': (51.4027, 21.1471),
    'Lubin': (51.4010, 16.2015), 'Chorzów': (50.2975, 18.9545), 'Tychy': (50.1218, 18.9873),
    'Gniezno': (52.5348, 17.5826), 'Leszno': (51.8406, 16.5749), 'Kalisz': (51.7611, 18.0910),
    'Elbląg': (54.1522, 19.4088), 'Siedlce': (52.1676, 22.2902), 'Wieliczka': (49.9870, 20.0640),
    'Żywiec': (49.6853, 19.1924), 'Gliwice': (50.2945, 18.6714), 'Mielec': (50.2873, 21.4233),
    'Stalowa Wola': (50.5826, 22.0533), 'Przemyśl': (49.7838, 22.7678), 'Ełk': (53.8280, 22.3647),
    'Suwałki': (54.1118, 22.9309), 'Koszalin': (54.1944, 16.1722), 'Słupsk': (54.4641, 17.0287),
    'Nowy Targ': (49.4775, 20.0320), 'Zakopane': (49.2992, 19.9496), 'Oświęcim': (50.0344, 19.2098),
    'Sosnowiec': (50.2863, 19.1041), 'Bochnia': (49.9690, 20.4300), 'Limanowa': (49.7056, 20.4219),
    'Kórnik': (52.2470, 17.0890), 'Tarnowo Podgórne': (52.4640, 16.6650), 'Komorniki': (52.3360, 16.8110),
    'Jabłonna': (52.3790, 20.9100), 'Ożarów Mazowiecki': (52.2100, 20.7970), 'Pruszków': (52.1700, 20.8120),
    'Grodzisk Mazowiecki': (52.1090, 20.6250), 'Łomianki': (52.3340, 20.8860), 'Brzesko': (49.9690, 20.6080),
    'Dobczyce': (49.8810, 20.0890), 'Skawina': (49.9750, 19.8280), 'Niepołomice': (50.0390, 20.2180),
    'Tymbark': (49.7290, 20.3240), 'Łowicz': (52.1070, 19.9450), 'Głogów': (51.6640, 16.0840),
    'Majdan (gm. Wiązowna)': (52.1900, 21.2500), 'Palmiry (gm. Czosnów)': (52.3700, 20.7900),
    'Czerwonak': (52.4650, 16.9800), 'Pieńków (gm. Czosnów)': (52.3920, 20.7440),
    'Ujeździec Mały (gm. Trzebnica)': (51.3350, 17.0100),
}
START = 'fakro'  # firma pokazana w karcie na starcie

# punkty kontrolne rzutu z prototypu: (szer., dł.) -> (x, y)
KONTROLA = [((49.6249, 20.6915), (394.8, 509.2)), ((52.7099, 16.3800), (135.4, 207.9)),
            ((49.6889, 21.7706), (459.4, 503.1)), ((49.8833, 19.4931), (322.7, 484.0)),
            ((54.3520, 18.6466), (271.7, 51.4))]


def dopasuj():
    # x = a*lon + b ; y = c*lat + e  (najmniejsze kwadraty, osobno dla osi)
    def lin(ps):
        n = len(ps); sx = sum(p for p, _ in ps); sy = sum(q for _, q in ps)
        sxx = sum(p * p for p, _ in ps); sxy = sum(p * q for p, q in ps)
        a = (n * sxy - sx * sy) / (n * sxx - sx * sx)
        return a, (sy - a * sx) / n
    ax = lin([(lon, x) for (lat, lon), (x, y) in KONTROLA])
    ay = lin([(lat, y) for (lat, lon), (x, y) in KONTROLA])
    return lambda lat, lon: (ax[0] * lon + ax[1], ay[0] * lat + ay[1])


def kropki():
    t = open(os.path.join(ROOT, 'propozycje', 'v2-c', 'index.html'), encoding='utf-8').read()
    m = re.search(r'<g class="mapa__kropki" aria-hidden="true">(.*?)</g>', t, re.S)
    return m.group(1)


def e(s):
    return html.escape(s or '', quote=True)


def main():
    marki = json.load(open(os.path.join(ROOT, 'data', 'marki.json'), encoding='utf-8'))
    rzut = dopasuj()
    firmy = sorted([m for m in marki if m.get('na_mapie')], key=lambda m: m['krotko'].lower().replace('ś', 's~'))
    dane_kolej = sorted(firmy, key=lambda m: m['slug'] != START)
    brak = [m['miasto'] for m in firmy if m['miasto'] not in MIASTA]
    if brak:
        raise SystemExit('Brak współrzędnych dla: %s' % ', '.join(sorted(set(brak))))
    # rozsunięcie firm z tego samego miasta po okręgu
    wg_miasta = {}
    for m in firmy:
        wg_miasta.setdefault(m['miasto'], []).append(m)
    poz = {}
    for miasto, lista in wg_miasta.items():
        x0, y0 = rzut(*MIASTA[miasto])
        n = len(lista)
        for i, m in enumerate(lista):
            if n == 1:
                poz[m['slug']] = (x0, y0)
            else:
                r = 10 + 4 * (n - 2)
                k = -math.pi / 2 + 2 * math.pi * i / n
                poz[m['slug']] = (x0 + r * math.cos(k), y0 + r * math.sin(k))
    piny = []
    for m in firmy:
        x, y = poz[m['slug']]
        anchor = 'start' if x < 110 else ('end' if x > 500 else 'middle')
        tx = x + (12 if anchor == 'start' else -12 if anchor == 'end' else 0)
        ty = y - 15 if anchor == 'middle' else y + 6
        piny.append(
            '<g class="pin" data-id="%s" data-x="%.0f" data-y="%.0f" tabindex="-1" role="button" aria-pressed="false" aria-label="%s, siedziba: %s">'
            '<circle class="pin__hit" cx="%.1f" cy="%.1f" r="15"/><circle class="pin__halo" cx="%.1f" cy="%.1f" r="17"/><circle class="pin__k" cx="%.1f" cy="%.1f" r="6.5"/>'
            '<text class="pin__n" x="%.1f" y="%.1f" text-anchor="%s">%s</text></g>'
            % (e(m['slug']), x, y, e(m['krotko']), e(m['miasto']), x, y, x, y, x, y, tx, ty, anchor, e(m['krotko'])))
    # siatka kropek jako osobny plik (maska CSS w kolorze tokenu --kropka); w HTML tylko pinezki
    with open(os.path.join(ROOT, 'assets', 'img', 'mapa-kropki.svg'), 'w', encoding='utf-8', newline='\n') as fk:
        fk.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 640 618">%s</svg>\n' % kropki())
    svg = '<g class="mapa__piny">%s</g>' % ''.join(piny)
    dane = [{
        'id': m['slug'], 'nazwa': m['nazwa'], 'krotko': m['krotko'], 'kategoria': m['kategoria'],
        'miasto': m['miasto'], 'miasto_opis': 'Siedziba: ' + m['miasto'] + (', woj. ' + m['wojewodztwo'] if m.get('wojewodztwo') else ''),
        'kapital': m['kapital'], 'fakt': m.get('fakt_zdanie') or '',
        'siedziba_zr': m.get('siedziba_zrodlo_nazwa'), 'siedziba_url': m.get('siedziba_zrodlo_url'),
        'kapital_zr': m.get('kapital_zrodlo_nazwa'), 'kapital_url': m.get('kapital_zrodlo_url'),
        'fakt_zr': m.get('zrodlo_nazwa'), 'fakt_url': m.get('zrodlo_url'),
    } for m in dane_kolej]
    js = json.dumps(dane, ensure_ascii=False).replace('</', '<\\/')
    lista = ''.join(
        '<li><button type="button" data-pokaz="%s" aria-pressed="false"><span class="adresy__n">%s</span>'
        '<span class="adresy__m">%s</span><span class="adresy__k">%s</span></button></li>'
        % (e(m['slug']), e(m['krotko']), e(m['miasto']), e(m['kategoria'])) for m in firmy)
    for rel in PLIKI:
        p = os.path.join(ROOT, rel)
        t = open(p, encoding='utf-8').read()
        t = re.sub(r'(<!-- MAPA:START -->).*?(<!-- MAPA:END -->)', lambda mm: mm.group(1) + '\n' + svg + '\n' + mm.group(2), t, flags=re.S)
        t = re.sub(r'(<!-- FIRMY:START -->).*?(<!-- FIRMY:END -->)',
                   lambda mm: mm.group(1) + '\n<script id="firmy" type="application/json">' + js + '</script>\n' + mm.group(2), t, flags=re.S)
        t = re.sub(r'(<!-- LISTA:START -->).*?(<!-- LISTA:END -->)', lambda mm: mm.group(1) + lista + mm.group(2), t, flags=re.S)
        t = re.sub(r'<span data-liczba-firm>\d*</span>', '<span data-liczba-firm>%d</span>' % len(firmy), t)
        open(p, 'w', encoding='utf-8', newline='\n').write(t)
    print('mapa: %d firm, %d miast' % (len(firmy), len(wg_miasta)))


if __name__ == '__main__':
    main()
