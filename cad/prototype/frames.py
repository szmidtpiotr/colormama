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
from shapely.prepared import prep

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parents[1] / 'simulation/output/800-montaz.dxf'

# LED module (mm). Diameter comes from the shop listing; confirm with gauge.stl.
SOCKET = 10.5        # pocket diameter
POCKET = 1.8         # pocket depth, PCB sits below the back face
TAB_IN = 4.1         # inner radius of the four tabs holding the PCB edge
TAB_W = 1.6
TAB_H = 0.8
PAD = 2.1            # solder pads sit at +-PAD along and across the module (photo of #1797)
PAD_L, PAD_W = 2.7, 1.25
GROOVE_W = 6.4       # groove for three wires between neighbouring sockets
GROOVE_H = 0.8
ARROW_H = 0.4        # engraved arrow from Din to Dout

# Frame between the modules and the back of the board
WALL_H = 5.6         # light channel height
CHANNEL = 0.8        # channel is wider than the cut-out by this much per side
FRAME_H = POCKET + TAB_H + WALL_H

# Cap closing the wiring space
CAP_PLATE = 2.0
CAP_SPACE = 5.0
CAP_WALL = 1.6
CABLE = 6.5

# Seat for a 3-pin straight header, open to the rear. Stock part #411 measured with calipers;
# a JST XH header would be 9.9 mm long, so the gauge also has a seat for that length.
HEADER = 10.94, 5.89
PLUG = HEADER[0] + .3, HEADER[1] + .3
PLUG_FLOOR = 1.2     # floor behind the header, takes the push of the plug
PLUG_SKIN = 0.2      # closed first layer over the opening, prints as a clean bridge, cut out by hand
PLUG_PINS = 8.0, 3.0 # opening for the pins with three AWG 22 wires already soldered on
PLUG_WALL = 1.2
PLUG_MARK = 0.6      # depth of the engraved marks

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
            origin=(dx, dy),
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
        circle(*p, SOCKET) for p in l['leds']])
    grooves = unary_union([
        LineString([a, b]).buffer(GROOVE_W / 2, cap_style='flat')
        for a, b in zip(l['leds'], l['leds'][1:]) if math.dist(a, b) < 16])
    tab = box(TAB_IN, -TAB_W / 2, SOCKET / 2 + .3, TAB_W / 2)
    windows = unary_union([
        circle(*p, SOCKET).difference(unary_union([placed(tab, p, a + 45 + 90 * k) for k in range(4)]))
        for p, a in zip(l['leds'], angles)])
    arrows = unary_union(arrow_marks(l, angles, pockets.union(grooves)))
    cavity = l['outer'].buffer(RIM - CAP_WALL).difference(
        unary_union([circle(x, y, 13) for x, y, _ in l['mounts']]))
    free = cavity.buffer(-1).difference(unary_union([circle(*p, SOCKET - 3) for p in l['leds']]))
    parts = free.geoms if hasattr(free, 'geoms') else [free]
    spot = max((polylabel(p, .1) for p in parts), key=lambda q: free.boundary.distance(q))
    ears = l['shell'].difference(l['outer'].buffer(RIM + .01))
    return dict(stroke=stroke, holes=holes, angles=angles, pockets=pockets, windows=windows, grooves=grooves, arrows=arrows,
                channel=stroke.buffer(CHANNEL), cavity=cavity, spot=spot, ears=ears,
                plug=plug_seat(l, cavity, spot, holes, angles),
                spot_room=free.boundary.distance(spot), ribs=ribs(l, stroke))


def plug_seat(l, cavity, spot, holes, angles):
    """Place the connector seat in the cap, clear of solder pads and the cable hole."""
    w, h = PLUG
    boss = box(-w / 2 - PLUG_WALL, -h / 2 - PLUG_WALL, w / 2 + PLUG_WALL, h / 2 + PLUG_WALL)
    pins = box(-PLUG_PINS[0] / 2, -PLUG_PINS[1] / 2, PLUG_PINS[0] / 2, PLUG_PINS[1] / 2)
    x, y = w / 2 + 2.2, h / 2 + 1.4
    marks = unary_union([box(x - 1.3, -.4, x + 1.3, .4), box(x - .4, -1.3, x + .4, 1.3), box(-3, y - .4, 3, y + .4)])
    busy = unary_union([g for p, a in zip(l['leds'], angles) for _, _, g in pads(p, a)])
    room = cavity.buffer(.3).difference(spot.buffer(CABLE / 2 + .8))
    plate = l['shell'].difference(holes.union(spot.buffer(CABLE / 2))).buffer(-.8)
    prep(room), prep(plate)

    def score(q):
        px, py, a = q
        if not room.contains(Point(px, py)) or not room.contains(placed(boss, (px, py), a)):
            return -1
        if not plate.contains(placed(marks, (px, py), a)):
            return -1
        # up to 6 mm of clearance counts, then a short lead to the first LED wins
        return min(placed(pins, (px, py), a).distance(busy), 6) - .01 * math.dist((px, py), l['leds'][0])

    x0, y0, x1, y1 = room.bounds
    best = max(((px, py, a) for px in range(int(x0), int(x1) + 1, 2) for py in range(int(y0), int(y1) + 1, 2)
                for a in range(0, 360, 30)), key=score)
    for step, turn in ((1, 10), (.5, 5), (.25, 5)):
        best = max(((best[0] + i * step, best[1] + j * step, best[2] + k * turn)
                    for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)), key=score)
    assert score(best) > -1, 'no room for the connector'
    at = lambda g: placed(g, best[:2], best[2])
    return dict(place=best, body=at(box(-w / 2, -h / 2, w / 2, h / 2)), boss=at(boss), pins=at(pins), marks=at(marks),
                room=at(pins).distance(busy))


def arrow_marks(l, angles, busy):
    """One arrow per socket pointing from Din to Dout, plus a dot at the first LED."""
    solid = l['outer'].buffer(RIM - .8).difference(busy.buffer(.4))
    out = []
    for i, (p, a) in enumerate(zip(l['leds'], angles)):
        spots = []
        for side in (1, -1):
            for k in range(0, 61, 2):
                for sign in (1, -1):
                    t = math.radians(sign * k)
                    d = SOCKET / 2 + 1.7
                    c = (d * math.sin(t), side * d * math.cos(t))
                    mark = Polygon([(-1.2, -1.1), (1.2, 0), (-1.2, 1.1)])
                    shape = placed(translate(mark, *c), p, a)
                    if solid.contains(shape) and all(shape.distance(q) > .5 for q in out):
                        spots.append((k, shape, side))
        assert spots, ('no room for arrow', i + 1)
        k, shape, side = min(spots, key=lambda q: q[0])
        out.append(shape)
        if i == 0:
            dot = placed(Point(0, -side * (SOCKET / 2 + 1.7)).buffer(.9), p, a)
            assert solid.contains(dot)
            out.append(dot)
    return out


def pads(point, angle):
    """Solder pads as (net, row, polygon). Front view: minus lies left of the Din-Dout direction."""
    out = []
    for row, x in (('in', -PAD), ('out', PAD)):
        for net, y in (('-', PAD), ('D', 0), ('+', -PAD)):
            out.append((net, row, placed(box(x - PAD_L / 2, y - PAD_W / 2, x + PAD_L / 2, y + PAD_W / 2), point, angle)))
    return out


def wires(leds, angles):
    """Straight links between the facing pads of neighbouring modules."""
    out = []
    for i in range(len(leds) - 1):
        a = {n: g for n, row, g in pads(leds[i], angles[i]) if row == 'out'}
        b = {n: g for n, row, g in pads(leds[i + 1], angles[i + 1]) if row == 'in'}
        out.append({n: LineString([a[n].centroid, b[n].centroid]) for n in a})
    return out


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
    back = solid.difference(circle(r['spot'].x, r['spot'].y, CABLE))
    parts = {
        'Ramka': [(solid.difference(unary_union([r['pockets'], r['grooves'], r['arrows']])), 0, ARROW_H),
                  (solid.difference(r['pockets'].union(r['grooves'])), ARROW_H, GROOVE_H),
                  (solid.difference(r['pockets']), GROOVE_H, POCKET),
                  (solid.difference(r['windows']), POCKET, POCKET + TAB_H),
                  (solid.difference(r['channel']), POCKET + TAB_H, FRAME_H)],
        'Pokrywa': [(back.difference(r['plug']['body'].union(r['plug']['marks'])), 0, PLUG_MARK),
                    (back.difference(r['plug']['body']), PLUG_MARK, CAP_PLATE),
                    (r['plug']['boss'], CAP_PLATE, CAP_PLATE + PLUG_SKIN),
                    (r['plug']['boss'].difference(r['plug']['pins']), CAP_PLATE + PLUG_SKIN, CAP_PLATE + PLUG_FLOOR),
                    (solid.difference(r['cavity']), CAP_PLATE, top)],
        'Atrapa': [(ears.union(body).difference(r['stroke']).union(bars).difference(holes), 0, RIB_H),
                   (ears.union(body).difference(r['stroke']).difference(holes), RIB_H, DUMMY_EAR),
                   (body.difference(r['stroke']), DUMMY_EAR, BOARD - RESIN),
                   (body.difference(seat), BOARD - RESIN, BOARD)],
        'Mleczna': [(r['stroke'].buffer(SEAT - SEAT_GAP), 0, RESIN)],
    }
    return r, parts


def plug_gauge():
    """Connector seats, 1 to 4 dots: 0.2 mm tighter, as in the caps, 0.2 mm looser, JST XH length."""
    plate = box(0, 0, 67.5, 14)
    seats, pins, dots = [], [], []
    sizes = [(PLUG[0] + d, PLUG[1] + d) for d in (-.2, 0, .2)] + [(10.2, PLUG[1])]
    for i, (w, h) in enumerate(sizes):
        c = 9 + 16.5 * i, 8.5
        seats.append(translate(box(-w / 2, -h / 2, w / 2, h / 2), *c))
        pins.append(translate(box(-PLUG_PINS[0] / 2, -PLUG_PINS[1] / 2, PLUG_PINS[0] / 2, PLUG_PINS[1] / 2), *c))
        dots += [circle(c[0] + 2.5 * (k - i / 2), 2.5, 1.5) for k in range(i + 1)]
    seats, pins, dots = unary_union(seats), unary_union(pins), unary_union(dots)
    return [(plate.difference(seats.union(dots)), 0, PLUG_MARK), (plate.difference(seats), PLUG_MARK, CAP_PLATE),
            (plate, CAP_PLATE, CAP_PLATE + PLUG_SKIN),
            (plate.difference(pins), CAP_PLATE + PLUG_SKIN, CAP_PLATE + PLUG_FLOOR)]


if __name__ == '__main__':
    gauge = stack(plug_gauge())
    assert gauge.isValid() and len(gauge.Solids()) == 1
    gauge.exportStl(str(ROOT / 'stl/Probnik-XH.stl'), .02, .1)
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
