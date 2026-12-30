"""CNC drawings for 12 mm birch plywood and one 4 mm cutter, matching the printed frames and covers.

Same letters and zero point as cnc.py. Seen from the back, so the lettering is mirrored:
the marks for the screws and the seats for the covers are on that side.
Run: python3 cnc_plywood.py
"""
import ezdxf
from shapely import Point
from shapely.affinity import translate
from shapely.ops import unary_union

import cnc
import covers
import frames as f

OUT = cnc.OUT / 'sklejka'
TOOL = 4.0
BOARD = 920, 205         # equal border of about 60 mm around the lettering, like a passe-partout
REACH = TOOL / 2 + .05   # inside corners are a little wider than the cutter
SEAT_GAP = .3            # per side between a printed cover and its seat
SEAT_DEPTH = 1.8         # covers are 1.6 mm thick at the rim
MARK_DEPTH = 1.0         # then drill 2 mm, 8 mm deep: 3 x 25 screws go 9.8 mm into the 12 mm sheet
FILES = {'COLORMAMA-sklejka-fi4-TYL.dxf': False, 'COLORMAMA-sklejka-fi4-TYL-przeslony.dxf': True}


def opened(region):
    return region.buffer(-REACH, quad_segs=64).buffer(REACH, quad_segs=64)


def seats():
    """Seat outlines in the coordinates of the source drawing."""
    out = {}
    for name, l in f.read_letters().items():
        plate = covers.cover(l)['plate']
        seat = opened(plate.buffer(SEAT_GAP, quad_segs=32)).simplify(.005)
        assert plate.difference(seat).area < .01, name
        out[name] = translate(seat, *l['origin'])
    return out


def export(path, with_seats):
    items = cnc.rings()
    cx, cy = cnc.centre(items)
    doc = ezdxf.new('R2010', units=4)
    layers = [('LITERY', 1), ('SRODKI', 5), ('ZNACZNIKI', 3), ('OBRYS', 30), (cnc.NOTE, 8)] + ([('GNIAZDA', 6)] if with_seats else [])
    for name, color in layers:
        doc.layers.add(name, color=color)
    space = doc.modelspace()
    for pts, island, _ in sorted(items, key=lambda q: not q[1]):
        space.add_lwpolyline([(cx - x, y - cy, -b) for x, y, b in pts], format='xyb', close=True,
                             dxfattribs={'layer': 'SRODKI' if island else 'LITERY'})
    for x, y in cnc.screws():
        space.add_circle((cx - x, y - cy), TOOL / 2, dxfattribs={'layer': 'ZNACZNIKI'})
    if with_seats:
        for seat in seats().values():
            for p in f.polygons(seat):
                for ring in (p.exterior, *p.interiors):
                    space.add_lwpolyline([(cx - x, y - cy) for x, y in ring.coords[:-1]], close=True,
                                         dxfattribs={'layer': 'GNIAZDA'})
    w, h = BOARD[0] / 2, BOARD[1] / 2
    note = {'layer': cnc.NOTE}
    space.add_lwpolyline([(-w, -h), (w, -h), (w, h), (-w, h)], close=True, dxfattribs={'layer': 'OBRYS'})
    space.add_line((-8, 0), (8, 0), dxfattribs=note)
    space.add_line((0, -8), (0, 8), dxfattribs=note)
    space.add_text('TYL SKLEJKI - NAPIS W LUSTRZE - FREZ 4 MM', height=9, dxfattribs=note).set_placement((-w + 20, h - 25))
    doc.saveas(path)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for file, with_seats in FILES.items():
        export(OUT / file, with_seats)
    print('OK', OUT)
