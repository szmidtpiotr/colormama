"""One fit gauge for the LED module #1797 (eight sockets with tabs) and the 3-pin header #411 (four seats).

Sizes in mm are engraved on both faces.
Modules measure 8.9 to 9.12 mm across the flats, corners are wider (about 9.5 mm from the photo).
Run: python3 gauge.py   (also needs matplotlib)
"""
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely import Polygon, box
from shapely.affinity import scale, translate
from shapely.ops import unary_union

import frames as f

SIZES = 8.9, 9.1, 9.3, 9.5, 9.7, 9.9, 10.1, 10.3
TAB_IN = 3.9     # tabs reach 0.2 mm further in than in frames.py, the module is smaller than assumed
STEP = 16.6, 18
HEADERS = 10.2, 11.04, 11.24, 11.44     # seat lengths, the first one for a 9.9 mm JST XH header
ROW = 16         # connector row in front of the LED rows
MARK = .6


def label(text, x, y, mirror):
    shape = Polygon()
    for ring in TextPath((0, 0), text, size=5.2, prop=FontProperties(family='DejaVu Sans', weight='bold')).to_polygons():
        shape = shape.symmetric_difference(Polygon(ring).buffer(0))
    x0, y0, x1, y1 = shape.bounds
    shape = translate(shape, -(x0 + x1) / 2, -(y0 + y1) / 2)
    return translate(scale(shape, -1, 1, origin=(0, 0)) if mirror else shape, x, y)


def gauge():
    width = STEP[0] * 4 + 1
    plate, seat_plate = box(0, ROW, width, ROW + STEP[1] * 2 + 1), box(0, 0, width, ROW)
    pockets, windows, back, front = [], [], [], []
    for i, d in enumerate(SIZES):
        x, y = STEP[0] * (i % 4 + .5) + .5, ROW + 11.8 + STEP[1] * (1 - i // 4)
        tab = box(TAB_IN, -f.TAB_W / 2, d / 2 + .3, f.TAB_W / 2)
        pockets.append(f.circle(x, y, d))
        windows.append(pockets[-1].difference(unary_union([f.placed(tab, (x, y), 45 + 90 * k) for k in range(4)])))
        back.append(label(f'{d:.1f}', x, y - 8.5, True))
        front.append(label(f'{d:.1f}', x, y - 8.5, False))
    seats, pins = [], []
    for i, w in enumerate(HEADERS):
        x, y = STEP[0] * (i + .5) + .5, 11.2
        h = f.PLUG[1] + (w - f.PLUG[0] if i else 0)
        seats.append(box(x - w / 2, y - h / 2, x + w / 2, y + h / 2))
        pins.append(box(x - f.PLUG_PINS[0] / 2, y - f.PLUG_PINS[1] / 2, x + f.PLUG_PINS[0] / 2, y + f.PLUG_PINS[1] / 2))
        back.append(label(f'{w:.1f}', x, 4, True))
        front.append(label(f'{w:.1f}', x, 4, False))
    seats, pins = unary_union(seats), unary_union(pins)
    pockets, windows, back, front = map(unary_union, (pockets, windows, back, front))
    assert plate.union(seat_plate).buffer(-.4).contains(back) and back.distance(pockets.union(seats)) > .4
    top, thick = f.POCKET + f.TAB_H, f.CAP_PLATE + f.PLUG_FLOOR
    return [(plate.difference(pockets.union(back)), 0, MARK), (plate.difference(pockets), MARK, f.POCKET),
            (plate.difference(windows), f.POCKET, top - MARK), (plate.difference(windows.union(front)), top - MARK, top),
            (seat_plate.difference(seats.union(back)), 0, MARK), (seat_plate.difference(seats), MARK, f.CAP_PLATE),
            (seat_plate, f.CAP_PLATE, f.CAP_PLATE + f.PLUG_SKIN),
            (seat_plate.difference(pins), f.CAP_PLATE + f.PLUG_SKIN, thick - MARK),
            (seat_plate.difference(pins.union(front)), thick - MARK, thick)]


shape = f.stack(gauge())
assert shape.isValid() and len(shape.Solids()) == 1
shape.exportStl(str(f.ROOT / 'stl/Probnik.stl'), .02, .1)
