"""Check the plywood drawings against the frames and covers. Run: python3 check_plywood.py STL_DIR"""
import sys
from pathlib import Path

import ezdxf
import trimesh
from ezdxf.path import make_path
from shapely import Point, Polygon
from shapely.affinity import scale, translate
from shapely.ops import unary_union

import cnc
import cnc_plywood as ply
import frames as f


def read(path):
    doc = ezdxf.readfile(path)
    assert doc.units == 4 and not doc.audit().errors
    layer = {}
    for e in doc.modelspace():
        if e.dxftype() == 'LWPOLYLINE':
            assert e.closed
            layer.setdefault(e.dxf.layer, []).append(Polygon([(v.x, v.y) for v in make_path(e).flattening(.001, segments=8)]))
        elif e.dxftype() == 'CIRCLE':
            layer.setdefault(e.dxf.layer, []).append(Point(*tuple(e.dxf.center)[:2]))
    return layer


def filled(rings):
    out = Polygon()
    for r in sorted(rings, key=lambda p: -p.area):
        out = out.symmetric_difference(r)
    return out


def section(mesh, z):
    return filled([Polygon(r[:, :2]) for r in mesh.section([0, 0, 1], [0, 0, z]).discrete if len(r) > 3])


mirror = lambda g: scale(g, -1, 1, origin=(0, 0))

def main():
    base, full = (read(ply.OUT / n) for n in ply.FILES)
    cut = mirror(unary_union(base['LITERY']).difference(unary_union(base['SRODKI'])))
    old = cnc.rings()
    cx, cy = cnc.centre(old)
    want = unary_union([p for _, i, p in old if not i]).difference(unary_union([p for _, i, p in old if i]))
    assert cut.symmetric_difference(translate(want, -cx, -cy)).area < .01
    for region, name in ((cut, 'letters'), (mirror(filled(full['GNIAZDA'])), 'seats')):
        reach = region.buffer(-2, quad_segs=64).buffer(2, quad_segs=64)
        print(name, f'left by a 4 mm cutter: {region.difference(reach.buffer(.005)).area:.4f} mm2')
        assert region.difference(reach.buffer(.005)).area < .01
    seat = mirror(filled(full['GNIAZDA']))
    board, = [mirror(p) for p in base['OBRYS']]
    x0, y0, x1, y1 = board.bounds
    a0, b0, a1, b1 = cut.bounds
    shells = unary_union([translate(l['shell'], l['origin'][0] - cx, l['origin'][1] - cy) for l in f.read_letters().values()])
    print(f'board {x1 - x0:.1f} x {y1 - y0:.1f}, lettering {a1 - a0:.1f} x {b1 - b0:.1f}, border',
          [round(v, 1) for v in (a0 - x0, x1 - a1, b0 - y0, y1 - b1)], f'frames to edge {shells.distance(board.exterior):.1f} mm')
    assert board.contains(shells)
    marks = [mirror(p) for p in base['ZNACZNIKI']]
    assert len(marks) == 18 and (len(base['LITERY']), len(base['SRODKI'])) == (9, 8)
    for name, l in f.read_letters().items():
        ox, oy = l['origin'][0] - cx, l['origin'][1] - cy
        frame = translate(section(trimesh.load(Path(sys.argv[1]) / f'{name}-Ramka.stl'), 7.5), ox, oy)
        printed = section(trimesh.load(Path(sys.argv[1]) / f'{name}-Przeslona.stl'), .8)
        turn = translate(mirror(printed), l['shell'].bounds[2] + ox, oy)
        letter = max(f.polygons(cut), key=lambda p: p.intersection(turn).area)
        mine = max(f.polygons(seat), key=lambda p: p.intersection(turn).area)
        gap = turn.boundary.distance(mine.boundary)
        rest = frame.difference(unary_union([cut, seat])).area
        own = [p for p in marks if translate(l['shell'], ox, oy).buffer(1).contains(p)]
        holes = [h for h in (Polygon(r) for q in f.polygons(frame) for r in q.interiors) if h.area < 12]
        drift = max(min(h.centroid.distance(p) for p in own) for h in holes)
        depth = min(p.distance(mine) for p in own) - ply.TOOL / 2
        print(f'{name} cover overlap {turn.difference(mine).area:.3f} mm2, gap {gap:.2f}, frame covers letter {letter.intersection(frame).area:.3f},',
              f'wood under frame {rest:.0f} mm2, marks off by {drift:.3f}, wood beside a mark {depth:.1f} mm')
        assert turn.difference(mine).area < .02 and letter.intersection(frame).area < .01 and drift < .02 and len(holes) == 2


if __name__ == '__main__':
    main()
