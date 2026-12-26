"""1:1 A4 wiring sheets, seen from the back (soldering side).

Run: python3 wiring.py [O2 A7 ...]   one PDF per letter
     python3 wiring.py --all         COLORMAMA-lutowanie-A4.pdf: overview and all nine letters (needs pypdf)
"""
import io
import math
import sys

import cairosvg

import frames as f

# letters fed by one controller output, in data order
GROUPS = ('C1', 'O2', 'L3'), ('O4', 'R5'), ('M6', 'A7'), ('M8', 'A9')
COLORS = '#126f70', '#b3472b', '#6a4fa3', '#a8791a'
letters = f.read_letters()


def sheet(name):
    l = letters[name]
    r = f.layout(l)
    w, h = l['shell'].bounds[2:]
    ox, oy = (210 - w) / 2, 62
    X = lambda x: ox + w - x
    Y = lambda y: oy + h - y
    o = []

    def draw(g, style):
        for p in f.polygons(g):
            d = ''.join('M' + 'L'.join(f'{X(x):.2f},{Y(y):.2f}' for x, y in q.coords) + 'Z' for q in [p.exterior, *p.interiors])
            o.append(f'<path d="{d}" fill-rule="evenodd" {style}/>')

    def text(x, y, t, size=4, extra=''):
        o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-family="DejaVu Sans" fill="#16333d" {extra}>{t}</text>')

    draw(l['shell'].difference(r['holes']), 'fill="#eef1f1" stroke="#16333d" stroke-width=".3"')
    draw(r['stroke'], 'fill="#fff3d6" stroke="#c9a86a" stroke-width=".2"')
    draw(r['pockets'], 'fill="#fff" stroke="#126f70" stroke-width=".3"')
    draw(r['grooves'].difference(r['pockets']), 'fill="#dfe6e6"')
    draw(r['arrows'], 'fill="#16333d"')
    color = {'-': '#222', 'D': '#1c8f3c', '+': '#d02a1e'}
    for p, a in zip(l['leds'], r['angles']):
        for net, _, g in f.pads(p, a):
            draw(g, f'fill="{color[net]}" fill-opacity=".45"')
    for link in f.wires(l['leds'], r['angles']):
        for net, g in link.items():
            (x0, y0), (x1, y1) = g.coords
            o.append(f'<line x1="{X(x0):.2f}" y1="{Y(y0):.2f}" x2="{X(x1):.2f}" y2="{Y(y1):.2f}" stroke="{color[net]}" stroke-width=".6" stroke-linecap="round"/>')
    for i, (p, a) in enumerate(zip(l['leds'], r['angles']), 1):
        o.append(f'<circle cx="{X(p[0]):.2f}" cy="{Y(p[1]):.2f}" r="1.75" fill="#fff"/>')
        text(X(p[0]), Y(p[1]) + .95, i, 2.6, 'text-anchor="middle" font-weight="bold"')
    draw(r['plug']['body'], 'fill="none" stroke="#b3472b" stroke-width=".5" stroke-dasharray="1.2 .7"')
    for place, t in zip(r['plug']['places'], ('IN', 'OUT')):
        spots = [(place[0] + d * math.cos(math.radians(t)), place[1] + d * math.sin(math.radians(t)))
                 for d in range(0, 40, 2) for t in range(0, 360, 15)]
        q = f.Point(next(p for p in spots if all(abs(p[0] - x) > 9.5 or abs(p[1] - y) > 7 for x, y in l['leds'])
                         and all(math.dist(p, (x, y)) > 9 for x, y, _ in l['mounts'])))      # nearest free spot
        if math.dist(place[:2], (q.x, q.y)) > 6:
            o.append(f'<line x1="{X(place[0]):.2f}" y1="{Y(place[1]):.2f}" x2="{X(q.x):.2f}" y2="{Y(q.y):.2f}" stroke="#b3472b" stroke-width=".4"/>')
        halo = f'x="{X(q.x):.2f}" y="{Y(q.y) + 1.2:.2f}" font-size="3.4" font-family="DejaVu Sans" font-weight="bold" text-anchor="middle"'
        o.append(f'<text {halo} fill="#fff" stroke="#fff" stroke-width="1.2">{t}</text><text {halo} fill="#b3472b">{t}</text>')
    group = next(g for g in GROUPS if name in g)
    before = sum(len(letters[g]['leds']) for g in group[:group.index(name)])
    text(15, 18, f'{name}  •  lutowanie od tyłu  •  {len(l["leds"])} LED', 6)
    nxt = f'OUT idzie do {group[group.index(name) + 1]}.' if l['chained'] else 'Ostatnia w grupie, bez wyjścia.'
    src = f'IN z {group[group.index(name) - 1]}.' if before else 'IN ze sterownika.'
    lines = [f'Grupa {"-".join(group)}. {src} {nxt} Diody {before + 1}–{before + len(l["leds"])} w grupie.']
    if name == 'A9':
        lines.append('To litera A wydrukowana jako pierwsza. Układ diod jest ten sam, gniazda są płytsze.')
    if name[0] in 'MR':
        lines.append('Przewody w tej literze się krzyżują, więc użyj izolowanych na całej długości.')
    for i, t in enumerate(lines + [
'Skala 1:1, druk 100%. Strzałka na ramce pokazuje kierunek Din → Dout, kropka to pierwsza dioda.',
            'Czarny: minus (GND). Zielony: dane, z Dout do Din następnej płytki. Czerwony: plus (5 V).',
            'Przed wklejeniem sprawdź napisy na płytce, bo położenie plusa i minusa odczytano ze zdjęcia.',
            'Czerwony przerywany prostokąt to złącze w pokrywie: IN to wejście, OUT to wyjście do następnej litery.']):
        text(15, 27 + 6 * i, t, 3.6)
    y0 = oy + h + 22
    if y0 < 262:
        o.append(f'<circle cx="35" cy="{y0 + 10}" r="10" fill="#fff" stroke="#126f70" stroke-width=".4"/>')
        for k, t in enumerate('−D+'):
            for dy in (5, 12):
                o.append(f'<rect x="{29.2 + k * 4.6}" y="{y0 + dy - 1}" width="2.4" height="5" rx="1.2" fill="#8a989c"/>')
            text(30.4 + k * 4.6, y0 + 11.3, t, 2.6, 'text-anchor="middle"')
        text(35, y0 + 3.2, 'Din', 2.8, 'text-anchor="middle"')
        text(35, y0 + 19, 'Dout', 2.6, 'text-anchor="middle"')
        text(50, y0 + 9, 'Płytka od tyłu, powiększona 2×.', 3.6)
        text(50, y0 + 15, 'Od strony Din: minus po lewej, dane w środku, plus po prawej.', 3.6)
    o.append('<path d="M55 284H155M55 282V286M155 282V286" stroke="#16333d" stroke-width=".3" fill="none"/>')
    text(105, 281, '100 mm', 3.4, 'text-anchor="middle"')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297"><defs>'
           '<marker id="a" markerWidth="5" markerHeight="5" refX="2.2" refY="1.5" orient="auto"><path d="M0 0L3 1.5L0 3Z" fill="#b3472b"/></marker></defs>'
           '<rect width="210" height="297" fill="#fff"/>' + ''.join(o) + '</svg>')
    return cairosvg.svg2pdf(bytestring=svg.encode())


def overview():
    """The whole sign from the back on one landscape page: module order, groups and cables."""
    k = 277 / (max(l['origin'][0] + l['shell'].bounds[2] for l in letters.values()) - min(l['origin'][0] for l in letters.values()))
    left = min(l['origin'][0] for l in letters.values())
    o = ['<rect width="297" height="210" fill="#fff"/>']
    X = lambda l, x: 287 - (l['origin'][0] + x - left) * k
    Y = lambda l, y: 118 - (l['origin'][1] + y - 34) * k

    def text(x, y, t, size, fill='#16333d', extra=''):
        o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" font-family="DejaVu Sans" fill="{fill}" {extra}>{t}</text>')

    mid = 'text-anchor="middle" font-weight="bold"'
    text(10, 16, 'COLORMAMA  •  układ diod od tyłu', 6)
    for i, t in enumerate(['To strona lutowania, więc napis jest w lustrzanym odbiciu: C jest po prawej.',
                           'Numery to kolejność danych w literze, od 1. Każdy kolor to osobne wyjście sterownika.']):
        text(10, 25 + 6 * i, t, 3.8)
    for group, color in zip(GROUPS, COLORS):
        ends = []
        for name in group:
            l = letters[name]
            r = f.layout(l)
            for p in f.polygons(l['shell'].difference(r['holes'])):
                d = ''.join('M' + 'L'.join(f'{X(l, x):.2f},{Y(l, y):.2f}' for x, y in q.coords) + 'Z' for q in [p.exterior, *p.interiors])
                o.append(f'<path d="{d}" fill="#eef1f1" fill-rule="evenodd" stroke="{color}" stroke-width=".35"/>')
            line = ' '.join(f'{X(l, x):.2f},{Y(l, y):.2f}' for x, y in l['leds'])
            o.append(f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width=".5"/>')
            for i, (x, y) in enumerate(l['leds'], 1):
                o.append(f'<circle cx="{X(l, x):.2f}" cy="{Y(l, y):.2f}" r="1.6" fill="{color if i == 1 else "#fff"}" stroke="{color}" stroke-width=".3"/>')
                text(X(l, x), Y(l, y) + .65, i, 1.8, '#fff' if i == 1 else '#16333d', mid)
            cx = X(l, l['shell'].bounds[2] / 2)
            text(cx, 66, name, 5, color, mid)
            text(cx, 71, f'{len(l["leds"])} LED', 3, color, 'text-anchor="middle"')
            ends.append(cx)
        total = sum(len(letters[n]['leds']) for n in group)
        y = 132
        text(ends[0], y + 9, 'sterownik', 3, color, 'text-anchor="middle"')
        o.append(f'<path d="M{ends[0]:.2f} {y + 5}V{y - 5}m-1.2 2l1.2 -2l1.2 2" fill="none" stroke="{color}" stroke-width=".6"/>')
        for a, b in zip(ends, ends[1:]):
            o.append(f'<path d="M{a - 4:.2f} {y - 3}H{b + 4:.2f}m2 -1.2l-2 1.2l2 1.2" fill="none" stroke="{color}" stroke-width=".6"/>')
            text((a + b) / 2, y - 5, 'OUT → IN' if a < b else 'IN ← OUT', 2.6, color, 'text-anchor="middle"')
        text(ends[0], y + 14, f'{"-".join(group)}: {total} LED', 3.2, color, mid)
    text(10, 170, 'Następne strony: każda litera w skali 1:1, z przewodami i miejscem złącz. Drukuj w skali 100%.', 3.8)
    return cairosvg.svg2pdf(bytestring=('<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">'
                                        + ''.join(o) + '</svg>').encode())


if '--all' in sys.argv:
    from pypdf import PdfReader, PdfWriter
    out = PdfWriter()
    for page in [overview()] + [sheet(name) for name in letters]:
        out.append(PdfReader(io.BytesIO(page)))
    out.write(f.ROOT / 'COLORMAMA-lutowanie-A4.pdf')
    print('OK', len(out.pages), 'pages')
else:
    for name in sys.argv[1:] or ['O2', 'A7']:
        (f.ROOT / f'{name}-lutowanie-A4.pdf').write_bytes(sheet(name))
        print('OK', name)
