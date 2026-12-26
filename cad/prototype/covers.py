"""Temporary front covers for the frames, printed in transparent PETG.

The rim rests on the front face of the frame and a lip goes into the light channel.
Printed with the visible face down, no supports.
Run: python3 covers.py [O2 A7 ...]     STL files
     python3 covers.py --model DIR     editable model, beside the frames from partdown.py DIR --board
"""
import sys
from pathlib import Path

import ezdxf
from shapely import Point, Polygon
from shapely.affinity import scale, translate
from shapely.ops import unary_union

import frames as f

PLATE = 1.6      # visible face
RIM = 1.6        # rests on the frame around the light channel
LIP_H = 2.0      # how deep the lip goes into the 4.6 mm channel
LIP_W = 1.2
GAP = 0.2        # per side between the lip and the channel
NUB_H = 1.2      # small bumps that take up the gap, only next to the plate
NUB_STEP = 30
SMALL_HOLE = 40  # mm2, smaller openings inside a letter are closed
LED_TOP = f.POCKET + 1.6


def cover(l):
    stroke = l['outer'].difference(unary_union(l['islands'])) if l['islands'] else l['outer']
    channel = stroke.buffer(f.CHANNEL)
    plate = unary_union([Polygon(p.exterior, [q for q in p.interiors if Polygon(q).area > SMALL_HOLE])
                         for p in f.polygons(channel.buffer(RIM))])
    inner = channel.buffer(-GAP)
    lip = inner.difference(inner.buffer(-LIP_W))
    nubs = []
    for p in f.polygons(inner):
        for ring in (p.exterior, *p.interiors):
            k = max(3, round(ring.length / NUB_STEP))
            nubs += [ring.interpolate((i + .5) / k, normalized=True).buffer(.8) for i in range(k)]
    nubs = unary_union(nubs).intersection(channel)
    return dict(channel=channel, plate=plate, lip=lip, nubs=nubs)


def check(name, l, c):
    """The cover must rest on the frame, fit the channel and stay clear of the LEDs and screws."""
    face = l['shell'].difference(c['channel'])
    land = c['plate'].difference(c['channel'])
    assert land.difference(face).area < .01, (name, 'rim hangs outside the frame')
    assert c['lip'].union(c['nubs']).difference(c['channel']).area < .01, (name, 'lip')
    assert abs(c['lip'].distance(face) - GAP) < .02, (name, 'gap')
    head = min(c['plate'].distance(Point(x, y)) for x, y, _ in l['mounts'])
    assert head > 3.2, (name, 'screw head', head)
    air = f.FRAME_H - LIP_H - LED_TOP
    assert air > 1, (name, 'LED', air)
    return f'rests on {land.area:.0f} mm2, screw axis {head:.1f} mm away, {air:.1f} mm lip to LED'


def layers(l, c):
    """Turned over for printing: the visible face lies on the bed."""
    w = l['shell'].bounds[2]
    turn = lambda g: translate(scale(g, -1, 1, origin=(0, 0)), w, 0)
    return [(turn(c['plate']), 0, PLATE),
            (turn(c['lip'].union(c['nubs'])), PLATE, PLATE + NUB_H),
            (turn(c['lip']), PLATE + NUB_H, PLATE + LIP_H)]


def model(target, letters):
    import partdown as pd
    out = ['partdown 2', 'assembly "Przesłony liter COLORMAMA" {',
           pd.length('lift', 12, 0, 40, 'Uniesienie przesłon (0 = założone)'), '',
           f'  let front = {pd.n(f.FRAME_H)}', '']
    for name, l in letters.items():
        key, title = name.lower(), f'{name[0]} ({name[1]})'
        c = cover(l)
        check(name, l, c)
        doc = ezdxf.new('R2010')
        doc.units = ezdxf.units.MM
        for layer in ('plate', 'lip', 'nubs'):
            doc.layers.add(layer.upper())
            region = c['lip'].union(c['nubs']) if layer == 'nubs' else c[layer]
            for p in f.polygons(region):
                for ring in (p.exterior, *p.interiors):
                    doc.modelspace().add_lwpolyline(list(ring.coords)[:-1], close=True, dxfattribs={'layer': layer.upper()})
        doc.saveas(target / f'{key}_przeslona.dxf.txt')
        shape = lambda layer: f'{{ outline = import("{key}_przeslona.dxf", layer: "{layer}") }}'
        part = pd.head(f'Przesłona {title}', '#cfe3ea', 'PETG')
        part = [line for line in part if not line.startswith('  or made')]
        part += [pd.length('plate', PLATE, .8, 4, 'Grubość przesłony'),
                 pd.length('lip', LIP_H, 1.4, 3, 'Głębokość rantu w literze'), '',
                 '  // Front, opiera się na krawędzi litery', f'  sketch plate_plan on xy {shape("PLATE")}',
                 '  face = extrude(plate_plan, plate)',
                 f'  // Rant wchodzi w kanał światła z luzem {pd.n(GAP)} mm', f'  sketch lip_plan on xy {shape("LIP")}',
                 '  rim = extrude(lip_plan, lip, down: true)',
                 '  // Małe garby kasują luz i przytrzymują przesłonę', f'  sketch nub_plan on xy {shape("NUBS")}',
                 f'  nubs = extrude(nub_plan, {pd.n(NUB_H)}, down: true)', '',
                 '  // Frontem na stole, bez podpór', '  frame print_bed = place(face.top, at: [0, 0])', '  ' + pd.PLACE, '}']
        pd.write(target / f'{key}_przeslona.part.txt', part)
        x, y = map(pd.n, l['origin'])
        for body, z in (('ramka', '0'), ('diody', '0'), ('przeslona', 'front + lift')):
            b = f'{key}_{body}'
            out += [f'  use {b} = part("{b}.part")', f'  frame {b}_place = place(origin: [{x}, {y}, {z}], z: [0, 0, 1], x: [1, 0, 0])',
                    f'  joint {b}_joint = fixed({b}_place, {b}.seat, same_way: true)']
    pd.write(target / 'main.asm.txt', out + ['}'])


if __name__ == '__main__':
    letters = f.read_letters()
    if '--model' in sys.argv:
        model(Path(sys.argv[-1]), letters)
        sys.exit()
    total = 0
    for name in sys.argv[1:] or letters:
        l = letters[name]
        c = cover(l)
        note = check(name, l, c)
        shape = f.stack(layers(l, c))
        assert shape.isValid() and len(shape.Solids()) == 1, (name, len(shape.Solids()))
        shape.exportStl(str(f.ROOT / 'stl' / f'{name}-Przeslona.stl'), .02, .1)
        b = shape.BoundingBox()
        total += shape.Volume()
        print('OK', name, f'{b.xlen:.1f} x {b.ylen:.1f} x {b.zlen:.1f}', f'{shape.Volume() / 1000:.1f} cm3', note, flush=True)
    print(f'{total / 1000 * 1.27:.0f} g')
