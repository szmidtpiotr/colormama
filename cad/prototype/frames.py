"""Prototype LED frames, caps, board dummies and diffusers for the 800 mm sign.

Every part is a stack of 2D layers extruded along Z, so all of them print flat
without supports. Run: python3 frames.py [O2 A7 ...] [--step]
"""
import csv
import math
import sys
from pathlib import Path

import cadquery as cq
import ezdxf
from shapely import LineString, Point, Polygon, box
from shapely.affinity import rotate, translate
from shapely.ops import polylabel, unary_union

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / 'simulation/output/800-montaz.dxf'

# LED module (mm). Diameter comes from the shop listing; confirm with gauge.stl.
SOCKET = 10.5        # pocket diameter
POCKET = 1.8         # pocket depth, PCB sits below the back face
TAB_IN = 4.1         # inner radius of the four tabs holding the PCB edge
TAB_W = 1.6
TAB_H = 0.8
NOTCH = 0.5          # small notch marking the Din side

# Frame between the modules and the back of the board
WALL_H = 5.6         # light channel height
CHANNEL = 0.8        # channel is wider than the cut-out by this much per side
FRAME_H = POCKET + TAB_H + WALL_H

# Cap closing the wiring space
CAP_PLATE = 2.0
CAP_SPACE = 5.0
CAP_WALL = 1.6
CABLE = 6.5

# Board dummy: 22.5 mm of empty cut-out plus a 2.5 mm diffuser seat
BOARD = 25.0
RESIN = 2.5
SEAT = 0.6
SEAT_GAP = 0.2
RIB_W, RIB_H = 1.2, 3.0
DUMMY_EAR = 6.0
RIM = 4.0            # frame outline outside the letter contour


def read_letters():
    layers = {}
    for e in ezdxf.readfile(SOURCE).modelspace():
        if e.dxftype() == 'LWPOLYLINE':
            layers.setdefault(e.dxf.layer, []).append(Polygon(e.get_points('xy')))
        elif e.dxftype() == 'CIRCLE':
            layers.setdefault(e.dxf.layer, []).append((*tuple(e.dxf.center)[:2], e.dxf.radius))
    leds = {}
    with open(ROOT / 'order-800.csv') as f:
        for r in csv.DictReader(f):
            leds.setdefault(r['letter'], []).append((float(r['x_mm']), float(r['y_mm'])))
    contours = layers['LETTER']
    letters = {}
    for name, points in leds.items():
        shell = next(p for p in layers['FLANGE'] if p.contains(Point(points[0])))
        outer = max((p for p in contours if shell.contains(p)), key=lambda p: p.area)
        islands = [p for p in contours if p is not outer and outer.contains(p)]
        dx, dy = shell.bounds[:2]
        move = lambda g: translate(g, -dx, -dy)
        letters[name] = dict(
            shell=move(shell).simplify(.02), outer=move(outer).simplify(.02),
            islands=[move(p).simplify(.02) for p in islands],
            leds=[(x - dx, y - dy) for x, y in points],
            mounts=[(x - dx, y - dy, r) for x, y, r in layers['MOUNT'] if shell.contains(Point(x, y))],
        )
    return letters


def directions(leds):
    """Angle from Din to Dout for every module, following the drawing order."""
    out = []
    for i, p in enumerate(leds):
        a = leds[i - 1] if i and math.dist(leds[i - 1], p) < 16 else p
        b = leds[i + 1] if i + 1 < len(leds) and math.dist(leds[i + 1], p) < 16 else p
        out.append(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return out


def placed(shape, point, angle):
    return translate(rotate(shape, angle, origin=(0, 0)), *point)


def circle(x, y, d):
    return Point(x, y).buffer(d / 2, 24)


def layout(l):
    """All 2D regions of one letter."""
    stroke = l['outer'].difference(unary_union(l['islands'])) if l['islands'] else l['outer']
    holes = unary_union([circle(x, y, 2 * r) for x, y, r in l['mounts']])
    angles = directions(l['leds'])
    pockets = unary_union([
        circle(*p, SOCKET).union(placed(box(-SOCKET / 2 - NOTCH, -.5, 0, .5), p, a))
        for p, a in zip(l['leds'], angles)])
    tab = box(TAB_IN, -TAB_W / 2, SOCKET / 2 + .3, TAB_W / 2)
    windows = unary_union([
        circle(*p, SOCKET).difference(unary_union([placed(tab, p, a + 45 + 90 * k) for k in range(4)]))
        for p, a in zip(l['leds'], angles)])
    cavity = l['outer'].buffer(RIM - CAP_WALL).difference(
        unary_union([circle(x, y, 13) for x, y, _ in l['mounts']]))
    free = cavity.buffer(-1).difference(unary_union([circle(*p, SOCKET - 3) for p in l['leds']]))
    parts = free.geoms if hasattr(free, 'geoms') else [free]
    spot = max((polylabel(p, .1) for p in parts), key=lambda q: free.boundary.distance(q))
    ears = l['shell'].difference(l['outer'].buffer(RIM + .01))
    return dict(stroke=stroke, holes=holes, angles=angles, pockets=pockets, windows=windows,
                channel=stroke.buffer(CHANNEL), cavity=cavity, spot=spot, ears=ears,
                spot_room=free.boundary.distance(spot), ribs=ribs(l, stroke))


def ribs(l, stroke):
    """Thin bridges holding the islands of the dummy, midway between LEDs."""
    out = []
    pts = l['leds']
    for island in l['islands']:
        c = island.representative_point() if island.area < 100 else island.centroid
        found = []
        for i, a in enumerate(pts):
            for b in pts[i + 1:]:
                d = math.dist(a, b)
                if d > 16:
                    continue
                m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
                for reach in (9, 11):
                    line = LineString([(m.x - nx * reach, m.y - ny * reach), (m.x + nx * reach, m.y + ny * reach)])
                    inside = [g for g in getattr(line.intersection(stroke), 'geoms', [line.intersection(stroke)])
                              if g.distance(m) < .01]
                    if not inside:
                        continue
                    g = inside[0]
                    ends = [Point(q) for q in (g.coords[0], g.coords[-1])]
                    outside = l['outer'].exterior
                    if any(e.distance(island) < .01 for e in ends) and any(e.distance(outside) < .01 for e in ends):
                        (x0, y0), (x1, y1) = g.coords[0], g.coords[-1]
                        n = math.dist((x0, y0), (x1, y1))
                        ex, ey = (x1 - x0) / n, (y1 - y0) / n
                        long = LineString([(x0 - ex, y0 - ey), (x1 + ex, y1 + ey)])
                        found.append((math.atan2(m.y - c.y, m.x - c.x), g.length, long.buffer(RIB_W / 2, cap_style='flat')))
                        break
        chosen = []
        for k in range(4 if island.area > 1000 else 3):
            best = max(found, key=lambda f: min([abs((f[0] - q[0] + math.pi) % (2 * math.pi) - math.pi) for q in chosen] or [0]) - .02 * f[1], default=None)
            if best and best not in chosen:
                chosen.append(best)
        out += [f[2] for f in chosen]
    return out


def polygons(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .01]


def extrude(region, z0, z1):
    solid = None
    for p in polygons(region):
        wp = cq.Workplane('XY', origin=(0, 0, z0))
        wire = lambda ring: cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in list(ring.coords)[:-1]], close=True)
        s = cq.Solid.extrudeLinear(wire(p.exterior), [wire(r) for r in p.interiors], cq.Vector(0, 0, z1 - z0))
        solid = wp.newObject([s]) if solid is None else solid.add(s)
    return solid.vals()


def stack(layers):
    solids = [s for region, z0, z1 in layers for s in extrude(region, z0, z1)]
    shape = solids[0].fuse(*solids[1:]) if len(solids) > 1 else solids[0]
    return shape


def build(l):
    r = layout(l)
    shell, holes = l['shell'], r['holes']
    solid = shell.difference(holes)
    body = l['outer'].buffer(RIM)
    seat = r['stroke'].buffer(SEAT)
    ears = shell.difference(holes)
    bars = unary_union(r['ribs']) if r['ribs'] else Polygon()
    top = CAP_PLATE + CAP_SPACE
    parts = {
        'Ramka': [(solid.difference(r['pockets']), 0, POCKET),
                  (solid.difference(r['windows']), POCKET, POCKET + TAB_H),
                  (solid.difference(r['channel']), POCKET + TAB_H, FRAME_H)],
        'Pokrywa': [(solid.difference(circle(r['spot'].x, r['spot'].y, CABLE)), 0, CAP_PLATE),
                    (solid.difference(r['cavity']), CAP_PLATE, top)],
        'Atrapa': [(ears.union(body).difference(r['stroke']).union(bars).difference(holes), 0, RIB_H),
                   (ears.union(body).difference(r['stroke']).difference(holes), RIB_H, DUMMY_EAR),
                   (body.difference(r['stroke']), DUMMY_EAR, BOARD - RESIN),
                   (body.difference(seat), BOARD - RESIN, BOARD)],
        'Mleczna': [(r['stroke'].buffer(SEAT - SEAT_GAP), 0, RESIN)],
    }
    return r, parts


if __name__ == '__main__':
    letters = read_letters()
    for name in [a for a in sys.argv[1:] if a != '--step'] or ['O2', 'A7']:
        r, parts = build(letters[name])
        for part, layers in parts.items():
            shape = stack(layers)
            assert shape.isValid(), (name, part)
            assert len(shape.Solids()) == 1, (name, part, len(shape.Solids()))
            file = ROOT / 'stl' / f'{name}-{part}'
            shape.exportStl(str(file) + '.stl', .02, .1)
            if '--step' in sys.argv:
                shape.exportStep(str(file) + '.step')
            b = shape.BoundingBox()
            print('OK', file.name, f'{b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}', f'{shape.Volume() / 1000:.1f} cm3', flush=True)
