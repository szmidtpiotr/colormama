"""Fit gauge for the LED module #1797: four real sockets with tabs, 1 to 4 dots.

The module measures 9.12 mm across its flats, corners are wider (about 9.5 mm from the photo).
Run: python3 socket_gauge.py
"""
from shapely import box
from shapely.ops import unary_union

import frames as f

SIZES = 9.3, 9.5, 9.7, 9.9
TAB_IN = 3.9     # tabs reach 0.2 mm further in than in frames.py, the module is smaller than assumed
STEP = 13.5


def gauge():
    plate = box(0, 0, STEP * len(SIZES) + 1, 17)
    pockets, windows, dots = [], [], []
    for i, d in enumerate(SIZES):
        c = 7.25 + STEP * i, 10.5
        tab = box(TAB_IN, -f.TAB_W / 2, d / 2 + .3, f.TAB_W / 2)
        pockets.append(f.circle(*c, d))
        windows.append(pockets[-1].difference(unary_union([f.placed(tab, c, 45 + 90 * k) for k in range(4)])))
        dots += [f.circle(c[0] + 2.5 * (k - i / 2), 2.8, 1.5) for k in range(i + 1)]
    pockets, windows, dots = map(unary_union, (pockets, windows, dots))
    return [(plate.difference(pockets.union(dots)), 0, f.PLUG_MARK), (plate.difference(pockets), f.PLUG_MARK, f.POCKET),
            (plate.difference(windows), f.POCKET, f.POCKET + f.TAB_H)]


shape = f.stack(gauge())
assert shape.isValid() and len(shape.Solids()) == 1
shape.exportStl(str(f.ROOT / 'stl/Probnik-dioda.stl'), .02, .1)
