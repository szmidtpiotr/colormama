"""Fit check of the milled plywood (DXF sent for milling) and the letters that were really printed.

Run: python3 fit_page.py V7_DIR A9_DIR
V7_DIR  unpacked ramki-v7.zip: every printed letter except the last A
A9_DIR  unpacked ramki-O-A-v5.zip: its A7 was printed first and is the last letter
Writes pasowanie/model.json (meshes and measurements) for pasowanie/index.html.
"""
import base64
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import Point, Polygon
from shapely.affinity import translate
from shapely.ops import unary_union

import cnc
import cnc_front as front
import frames as f
from check_plywood import read, section, filled

RESIN = 2.5


def pack(mesh, scale):
    """Vertices as int16 steps of `scale` mm, faces as uint32."""
    mesh.merge_vertices()
    v = np.round(mesh.vertices / scale)
    assert abs(v).max() < 32767
    return dict(s=scale, v=base64.b64encode(v.astype('<i2').tobytes()).decode(),
                f=base64.b64encode(mesh.faces.astype('<u4').tobytes()).decode())


def slab(region, z0, z1):
    parts = [trimesh.creation.extrude_polygon(p.simplify(.01), z1 - z0) for p in f.polygons(region) if p.area > .5]
    mesh = trimesh.util.concatenate(parts)
    mesh.apply_translation([0, 0, z0])
    return pack(mesh, .02)


hull = lambda g: unary_union([Polygon(p.exterior) for p in f.polygons(g)])
d = read(front.FILE)
centres = d['SRODKI']
cut = unary_union(d['LITERY']).difference(unary_union(centres))
board = d['OBRYS'][0]
wood = board.difference(cut)
spans = unary_union([p for p in f.polygons(cut.difference(filled(d['NA_WYLOT'])).buffer(-1).buffer(1)) if p.area > 12])
cx, cy = cnc.centre(cnc.rings())
letters, outlines = [], []
for name, l in f.read_letters().items():
    base, src = (Path(sys.argv[2]), 'A7') if name == 'A9' else (Path(sys.argv[1]), name)
    frame, cap = (trimesh.load(next(base.rglob(f'{src}-{k}.stl'))) for k in ('Ramka', 'Pokrywa'))
    ox, oy = l['origin'][0] - cx, l['origin'][1] - cy
    top = frame.bounds[1][2]
    face = translate(section(frame, top - .05), ox, oy)          # touches the back of the plywood
    outline = hull(face)
    letter = max(f.polygons(cut), key=lambda p: p.intersection(outline).area)
    holes = [h for h in (Polygon(r) for p in f.polygons(face) for r in p.interiors) if h.area < 12]
    own = [c for c in centres if hull(letter).contains(c)]
    m = dict(cover=round(face.intersection(cut).area, 2), clear=round(face.distance(letter), 2),
             rim=round(outline.exterior.distance(letter), 2), edge=round(outline.distance(board.exterior), 1),
             hole=round(min(h.centroid.distance(cut) for h in holes) - 1.5, 1),
             centres=[round(100 * face.intersection(c).area / c.area) for c in own])
    assert m['cover'] < .01 and m['clear'] > .7 and outline.contains(hull(letter)) and len(holes) == 2 and board.contains(outline), name
    outlines.append(outline)
    cap_top = cap.bounds[1][2]
    letters.append(dict(name=name, x=ox, y=oy, w=float(frame.bounds[1][0]), h=float(frame.bounds[1][1]), top=float(top),
                        cap=float(cap_top), fit=m, frame=pack(frame, .01), cover=pack(cap, .01)))
for i, item in enumerate(letters):
    item['fit']['gap'] = round(min(outlines[i].distance(o) for j, o in enumerate(outlines) if j != i), 1)
    print(item['name'], item['fit'])
out = dict(thick=front.THICK, wood=slab(wood, 0, front.THICK), bridges=slab(spans, 0, front.THICK - front.POCKET),
           resin=slab(cut, front.THICK - RESIN, front.THICK), letters=letters)
target = f.ROOT / 'pasowanie/model.json'
target.write_text(json.dumps(out))
print('OK', target.stat().st_size // 1000, 'kB')
