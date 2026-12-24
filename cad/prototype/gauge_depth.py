"""Second gauge for the LED module: deeper sockets with a widened mouth and the wire groove of the real frame.

The A frame printed with 9.7 mm x 1.8 mm sockets left the modules flush with the back or tilted, and some popped out.
Rows: socket depth. Columns: socket diameter. Both are engraved on the back.
Run: python3 gauge_depth.py
"""
from shapely import box
from shapely.ops import unary_union

import frames as f
from gauge import label

SIZES = 9.8, 9.9, 10.0
DEPTHS = 2.4, 2.8
MOUTH = .3, .4       # the mouth is wider by this much per side, over this depth
STEP = 20, 23
MARK = .6

layers = []
width = STEP[0] * len(SIZES)
for j, depth in enumerate(DEPTHS):
    y0 = j * STEP[1]
    plate = box(0, y0, width, y0 + STEP[1])
    y = y0 + 16
    pockets, mouths, windows, text = [], [], [], []
    for i, d in enumerate(SIZES):
        x = STEP[0] * (i + .5)
        tab = box(f.TAB_IN, -f.TAB_W / 2, d / 2 + .3, f.TAB_W / 2)
        pockets.append(f.circle(x, y, d))
        mouths.append(f.circle(x, y, d + 2 * MOUTH[0]))
        windows.append(pockets[-1].difference(unary_union([f.placed(tab, (x, y), 45 + 90 * k) for k in range(4)])))
        # back view is mirrored, so the text is too
        text.append(label(f'{d:.1f}', x, y - 13, True))
        text.append(label(f'{depth:.1f}', x, y - 7.8, True)) if i == 1 else None
    pockets, mouths, windows, text = map(unary_union, (pockets, mouths, windows, text))
    groove = box(4, y - f.GROOVE_W / 2, width - 4, y + f.GROOVE_W / 2)
    assert plate.buffer(-.8).contains(text) and text.distance(mouths.union(groove)) > .5
    layers += [(plate.difference(unary_union([mouths, groove, text])), 0, MOUTH[1]),
               (plate.difference(unary_union([pockets, groove, text])), MOUTH[1], MARK),
               (plate.difference(pockets.union(groove)), MARK, f.GROOVE_H),
               (plate.difference(pockets), f.GROOVE_H, depth),
               (plate.difference(windows), depth, depth + f.TAB_H)]
shape = f.stack(layers)
assert shape.isValid() and len(shape.Solids()) == 1
shape.exportStl(str(f.ROOT / 'stl/Probnik-glebokosc.stl'), .02, .1)
b = shape.BoundingBox()
print(f'{b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f} mm, {shape.Volume() / 1000:.1f} cm3')
