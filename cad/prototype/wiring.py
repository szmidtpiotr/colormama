"""1:1 A4 wiring sheet, seen from the back (soldering side)."""
import math
import sys

import cairosvg

import frames as f

letters = f.read_letters()
for name in sys.argv[1:] or ['O2', 'A7']:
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
    draw(r['plug']['body'], 'fill="none" stroke="#b3472b" stroke-width=".4" stroke-dasharray="1 .7"')
    for place, t in zip(r['plug']['places'], ('IN', 'OUT')):
        text(X(place[0]), Y(place[1]) + 1, t, 2.8, 'text-anchor="middle" font-weight="bold"')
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
    text(15, 18, f'{name}  •  lutowanie od tyłu  •  {len(l["leds"])} LED', 6)
    for i, t in enumerate([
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
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=str(f.ROOT / f'{name}-lutowanie-A4.pdf'))
    print('OK', name)
