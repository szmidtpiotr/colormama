"""CNC drawing for 12 mm birch plywood, 4 mm cutter, milled from the front.

The loose centres of the letters stay on bridges at the back of the sheet. Resin is
poured into the front of the letters and the bridges are cut off from the back later.
Run: python3 cnc_front.py
"""
import itertools
import math

import ezdxf
from shapely import LineString, Point
from shapely.affinity import translate
from shapely.ops import nearest_points, unary_union

import cnc
import cnc_plywood as ply
import frames as f

FILE = ply.OUT / 'COLORMAMA-sklejka-fi4-FRONT.dxf'
THICK = 12.0
POCKET = 9.0        # letters, whole shape
BRIDGE_W = 6.0      # bridges fill the last 3 mm
OVERLAP = .5        # how far a bridge reaches into the wood on both sides


def regions():
    """Outer letter shapes and loose centres, zero in the middle of the lettering, seen from the front."""
    items = cnc.rings()
    cx, cy = cnc.centre(items)
    pick = lambda flag: [translate(p, -cx, -cy) for _, i, p in items if i is flag]
    return pick(False), pick(True)


def bridges(outers, islands):
    """Two to four short bridges per centre, spread around it, straight to the surrounding wood."""
    out = []
    for island in islands:
        rim = next(o for o in outers if o.contains(island)).exterior
        others = unary_union([i for i in islands if i is not island])
        ring, c = island.exterior, island.centroid
        found = []
        for k in range(180):
            p = ring.interpolate(k / 180, normalized=True)
            q = nearest_points(p, rim)[1]
            line = LineString([p, q])
            # the bridge must leave its own centre at once and miss the others
            if line.intersection(island).length < .05 and line.distance(others) > BRIDGE_W / 2 + 1:
                found.append((line, math.atan2(p.y - c.y, p.x - c.x)))
        short = min(line.length for line, _ in found)
        found = [x for x in found if x[0].length < short * 1.45]
        n = 4 if ring.length > 150 else 3 if ring.length > 45 else 2
        turn = lambda a, b: abs(math.remainder(a - b, 2 * math.pi))
        best = max(itertools.combinations(found[::max(1, len(found) // 36)], n),
                   key=lambda s: min(min(turn(a[1], b[1]), a[0].distance(b[0]) / 8) for a, b in itertools.combinations(s, 2)))
        for line, _ in best:
            (x0, y0), (x1, y1) = line.coords
            u, v = (x1 - x0) / line.length, (y1 - y0) / line.length
            long = LineString([(x0 - u * OVERLAP, y0 - v * OVERLAP), (x1 + u * OVERLAP, y1 + v * OVERLAP)])
            out.append((long.buffer(BRIDGE_W / 2, cap_style='flat'), island))
    return out


def through(outers, islands, spans):
    """What is left to cut through under the pocket, with corners a 4 mm cutter can reach."""
    cut = unary_union(outers).difference(unary_union(islands))
    low = cut.difference(unary_union([b for b, _ in spans]))
    return [p.simplify(.003) for p in f.polygons(ply.opened(low)) if p.area > 13]


def export(path):
    items = cnc.rings()
    cx, cy = cnc.centre(items)
    outers, islands = regions()
    doc = ezdxf.new('R2010', units=4)
    for name, color in (('LITERY', 1), ('SRODKI', 5), ('NA_WYLOT', 6), ('OBRYS', 30), (cnc.NOTE, 8)):
        doc.layers.add(name, color=color)
    space = doc.modelspace()
    for pts, island, _ in sorted(items, key=lambda q: not q[1]):
        space.add_lwpolyline([(x - cx, y - cy, b) for x, y, b in pts], format='xyb', close=True,
                             dxfattribs={'layer': 'SRODKI' if island else 'LITERY'})
    for p in through(outers, islands, bridges(outers, islands)):
        for ring in (p.exterior, *p.interiors):
            space.add_lwpolyline(list(ring.coords)[:-1], close=True, dxfattribs={'layer': 'NA_WYLOT'})
    w, h = ply.BOARD[0] / 2, ply.BOARD[1] / 2
    note = {'layer': cnc.NOTE}
    space.add_lwpolyline([(-w, -h), (w, -h), (w, h), (-w, h)], close=True, dxfattribs={'layer': 'OBRYS'})
    space.add_line((-8, 0), (8, 0), dxfattribs=note)
    space.add_line((0, -8), (0, 8), dxfattribs=note)
    space.add_text('FRONT SKLEJKI 12 MM - NAPIS CZYTELNY - FREZ 4 MM', height=9, dxfattribs=note).set_placement((-w + 20, h - 25))
    doc.saveas(path)


if __name__ == '__main__':
    export(FILE)
    print('OK', FILE)
