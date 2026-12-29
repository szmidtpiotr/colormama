"""Check the front drawing: cutter reach, bridges, frames. Run: python3 check_front.py STL_DIR [preview.png data.json]"""
import json
import sys
from pathlib import Path

import trimesh
from shapely.affinity import translate
from shapely.ops import unary_union

import cnc
import cnc_front as front
import cnc_plywood as ply
import frames as f
from check_plywood import filled, read, section

d = read(front.FILE)
assert set(d) == {'LITERY', 'SRODKI', 'NA_WYLOT', 'OBRYS'}
assert (len(d['LITERY']), len(d['SRODKI']), len(d['OBRYS'])) == (9, 8, 1)
cut = unary_union(d['LITERY']).difference(unary_union(d['SRODKI']))
low = filled(d['NA_WYLOT'])
for region, name in ((cut, 'letters'), (low, 'through')):
    left = region.difference(region.buffer(-2, quad_segs=64).buffer(2, quad_segs=64).buffer(.01)).area
    print(f'{name}: left by a 4 mm cutter {left:.4f} mm2')
    assert left < .05
assert low.difference(cut.buffer(.01)).area < .01
board = d['OBRYS'][0]
bottom = board.difference(low)          # wood in the last 3 mm
pieces = f.polygons(bottom)
print('pieces after milling', len(pieces))
assert len(pieces) == 1, 'a centre is loose'
assert len(f.polygons(board.difference(cut))) == 9, 'eight centres and the board once the bridges are gone'
spans = f.polygons(cut.difference(low).buffer(-1).buffer(1))
spans = [s for s in spans if s.area > 12]
for i in sorted(d['SRODKI'], key=lambda p: p.centroid.x):
    x0, y0, x1, y1 = i.bounds
    n = sum(s.distance(i) < .1 for s in spans)
    print(f'centre {x1 - x0:.1f} x {y1 - y0:.1f}: {n} bridges')
    assert n >= 2
cx, cy = cnc.centre(cnc.rings())
shells = []
for name, l in f.read_letters().items():
    ox, oy = l['origin'][0] - cx, l['origin'][1] - cy
    frame = translate(section(trimesh.load(Path(sys.argv[1]) / f'{name}-Ramka.stl'), 7.5), ox, oy)
    shells.append(translate(l['shell'], ox, oy))
    assert frame.intersection(cut).area < .01, name
print('frames leave every letter open')

if len(sys.argv) > 2:
    import cairosvg

    def path(g, flip=False):
        s = -1 if flip else 1
        return ''.join('M' + 'L'.join(f'{s * x:.2f} {-y:.2f}' for x, y in r.simplify(.02).coords[:-1]) + 'Z'
                       for p in f.polygons(g) for r in (p.exterior, *p.interiors))

    w, h = ply.BOARD
    bridge = cut.difference(low)
    data = dict(W=w, H=h, FRONT=path(cut), LITERY=path(unary_union(d['LITERY'])), SRODKI=path(unary_union(d['SRODKI'])),
                WYLOT=path(low), MOSTKI=path(unary_union(spans)), TYL_WYLOT=path(low, True), TYL_MOSTKI=path(unary_union(spans), True))
    Path(sys.argv[3]).write_text(json.dumps(data))
    t = 'font-family="DejaVu Sans" font-size="13" fill="#222233"'
    box = f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="#e6cfa3" stroke="#a98a55"/>'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 520" width="2000" height="1040"><rect width="1000" height="520" fill="#fff"/>
<text x="40" y="24" {t}>Od przodu: litery wybrane na 9 mm, w głębi widać mostki (brązowe). Całość {w} × {h} mm</text>
<g transform="translate(500 140)">{box}<path d="{data['WYLOT']}" fill="#fffdf6" fill-rule="evenodd"/><path d="{data['MOSTKI']}" fill="#9a6a32"/><path d="{data['FRONT']}" fill="none" stroke="#7a5a2a" stroke-width=".8"/></g>
<text x="40" y="276" {t}>Od tyłu: mostki trzymają 8 środków, odcinasz je po związaniu żywicy</text>
<g transform="translate(500 392)">{box}<path d="{data['TYL_WYLOT']}" fill="#fffdf6" fill-rule="evenodd" stroke="#7a5a2a" stroke-width=".8"/><path d="{data['TYL_MOSTKI']}" fill="#c2281c" fill-opacity=".75"/></g></svg>'''
    cairosvg.svg2png(svg.encode(), write_to=sys.argv[2])
