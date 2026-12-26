"""Compare the CNC drawings with printed frame meshes. Run: python3 check_cnc.py STL_DIR

STL_DIR holds one frame per letter named like O2-Ramka.stl.
"""
import sys
from pathlib import Path

import ezdxf
import trimesh
from ezdxf.path import make_path
from shapely import Point, Polygon
from shapely.affinity import scale, translate
from shapely.ops import unary_union

import cnc
import frames as f


def read(path):
    doc = ezdxf.readfile(path)
    assert doc.units == 4 and not doc.audit().errors
    layer = {n: [] for n in ('LITERY', 'SRODKI', 'WKRETY')}
    for e in doc.modelspace():
        if e.dxftype() == 'LWPOLYLINE' and e.dxf.layer in layer:
            assert e.closed
            layer[e.dxf.layer].append(Polygon([(v.x, v.y) for v in make_path(e).flattening(.001, segments=8)]))
        elif e.dxftype() == 'CIRCLE':
            layer[e.dxf.layer].append(Point(*tuple(e.dxf.center)[:2]))
    return layer


def section(mesh, z):
    rings = [Polygon(r[:, :2]) for r in mesh.section([0, 0, 1], [0, 0, z]).discrete if len(r) > 3]
    rings.sort(key=lambda p: -p.area)
    body = rings[0]
    for r in rings[1:]:
        body = body.symmetric_difference(r)
    return rings[0], body


front, back = read(cnc.OUT / 'COLORMAMA-800-FRONT.dxf'), read(cnc.OUT / 'COLORMAMA-800-TYL.dxf')
cut = unary_union(front['LITERY']).difference(unary_union(front['SRODKI']))
flip = scale(unary_union(back['LITERY']).difference(unary_union(back['SRODKI'])), -1, 1, origin=(0, 0))
assert cut.symmetric_difference(flip).area < .01
assert (len(front['LITERY']), len(front['SRODKI']), len(front['WKRETY']), len(back['WKRETY'])) == (9, 8, 0, 18)
print('FRONT bounds', [round(v, 2) for v in cut.bounds], 'TYL is its mirror image')
cx, cy = cnc.centre(cnc.rings())
for name, l in f.read_letters().items():
    file = Path(sys.argv[1]) / f'{name}-Ramka.stl'
    if not file.exists():
        print(name, 'NO FRAME FILE')
        continue
    outline, body = section(trimesh.load(file), 5)
    ox, oy = l['origin'][0] - cx, l['origin'][1] - cy
    outline, body = translate(outline, ox, oy), translate(body, ox, oy)
    letter = max(f.polygons(cut), key=lambda p: p.intersection(outline).area)
    covered = letter.intersection(body).area
    holes = [Polygon(r) for r in f.polygons(body)[0].interiors]
    holes = [h for h in holes if h.area < 12]
    drift = [min(h.centroid.distance(Point(-p.x, p.y)) for p in back['WKRETY']) for h in holes]
    print(name, f'cut covered by frame {covered:.3f} mm2, gap {letter.distance(body):.2f} mm,',
          f'rim outside the cut {outline.boundary.distance(letter):.2f} mm,', f'{len(holes)} screw holes, offset {max(drift):.3f} mm')
    assert covered < .001 and len(holes) == 2 and max(drift) < .02
