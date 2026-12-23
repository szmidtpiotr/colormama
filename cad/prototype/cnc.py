"""CNC drawings for the letters cut through the 25 mm board, matching the frames.

Contours come from cutting/800/Colormama-800-CNC-D4.dxf (inside corners already
reachable with a 4 mm cutter). Zero is the centre of the lettering, units are mm.
Run: python3 cnc.py
"""
from pathlib import Path

import ezdxf
from ezdxf.path import make_path
from shapely import Polygon
from shapely.ops import unary_union

import frames as f

SOURCE = f.ROOT.parents[1] / 'cutting/800/Colormama-800-CNC-D4.dxf'
OUT = f.ROOT / 'cnc'
BOARD = (1000, 335)
PILOT_D = 2.0        # pilot holes for 3 x 25 wood screws, 10 mm deep from the back
NOTE = 'NIE_FREZOWAC'


def rings():
    out = []
    for e in ezdxf.readfile(SOURCE).modelspace().query('LWPOLYLINE'):
        flat = Polygon([(v.x, v.y) for v in make_path(e).flattening(.001, segments=8)])
        out.append((e.get_points('xyb'), flat))
    return [(pts, any(o is not p and o.contains(p) for _, o in out), p) for pts, p in out]


def centre(items):
    x0, y0, x1, y1 = unary_union([p for _, _, p in items]).bounds
    return (x0 + x1) / 2, (y0 + y1) / 2


def screws():
    return [(x + l['origin'][0], y + l['origin'][1]) for l in f.read_letters().values() for x, y, _ in l['mounts']]


def export(path, back):
    items = rings()
    cx, cy = centre(items)
    m = -1 if back else 1
    doc = ezdxf.new('R2010', units=4)
    for name, color in (('LITERY', 1), ('SRODKI', 5), (NOTE, 8)) + ((('WKRETY', 3),) if back else ()):
        doc.layers.add(name, color=color)
    space = doc.modelspace()
    for pts, island, _ in sorted(items, key=lambda q: not q[1]):
        space.add_lwpolyline([(m * (x - cx), y - cy, m * b) for x, y, b in pts], format='xyb', close=True,
                             dxfattribs={'layer': 'SRODKI' if island else 'LITERY'})
    if back:
        for x, y in screws():
            space.add_circle((m * (x - cx), y - cy), PILOT_D / 2, dxfattribs={'layer': 'WKRETY'})
    w, h = BOARD[0] / 2, BOARD[1] / 2
    note = {'layer': NOTE}
    space.add_lwpolyline([(-w, -h), (w, -h), (w, h), (-w, h)], close=True, dxfattribs=note)
    space.add_line((-8, 0), (8, 0), dxfattribs=note)
    space.add_line((0, -8), (0, 8), dxfattribs=note)
    text = 'TYL DESKI - NAPIS W LUSTRZE' if back else 'FRONT DESKI - NAPIS CZYTELNY'
    space.add_text(text, height=12, dxfattribs=note).set_placement((-w + 20, h - 35))
    doc.saveas(path)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    export(OUT / 'COLORMAMA-800-FRONT.dxf', False)
    export(OUT / 'COLORMAMA-800-TYL.dxf', True)
    print('OK', OUT)
